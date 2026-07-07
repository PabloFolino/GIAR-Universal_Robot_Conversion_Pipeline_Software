#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
=========================================================
GIAR - MuJoCo Robot Import Pipeline
STEP 1 - XML EXTRACTOR
=========================================================

Reads a MuJoCo XML robot definition and generates a
complete robot database without interpretation.

Version: 2.0
=========================================================
"""

import json
import logging
from pathlib import Path
from datetime import datetime
import xml.etree.ElementTree as ET


# =========================================================
# GLOBAL COUNTERS
# =========================================================
body_counter = 0
joint_counter = 0
mesh_counter = 0
geom_counter = 0
site_counter = 0
actuator_counter = 0
sensor_counter = 0

# =========================================================
# CONFIG
# =========================================================
def load_config():

    script_dir = (
        Path(__file__)
        .resolve()
        .parent
    )

    config_file = (
        script_dir /
        "config.json"
    )

    if not config_file.exists():

        raise FileNotFoundError(
            f"config.json not found: "
            f"{config_file}"
        )

    with open(
        config_file,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)

# =========================================================
# PATHS
# =========================================================
def setup_paths(config):

    project_dir = (
        Path(__file__)
        .resolve()
        .parent
    )

    robot = config["robot_definition"]["robot"]

    input_dir = (
        project_dir /
        config["paths"]["input_root"] /
        robot
    )

    output_dir = (
        project_dir /
        config["paths"]["output_root"] /
        robot
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    return (
        robot,
        input_dir,
        output_dir
    )
def verify_mesh_files(
    database,
    input_dir,
    config,
    logger
):

    missing = 0

    for mesh_name, mesh_data in database["meshes"].items():

        mesh_file = (
            input_dir /
            config["robot_definition"]["mesh_directory"] /
            mesh_data["file"]
        )

        exists = mesh_file.exists()

        mesh_data["exists"] = exists
        mesh_data["absolute_file"] = str(mesh_file)

        if not exists:

            missing += 1

            logger.error(
                f"Missing mesh: {mesh_name}"
            )

    logger.info(
        f"Missing meshes: {missing}"
    )

# =========================================================
# LOGGER
# =========================================================
def setup_logger(
    output_dir,
    config
):

    log_file = (
        output_dir /
        config["step1"]["output_log"]
    )

    logger = logging.getLogger()
    if logger.handlers:
        logger.handlers.clear()

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "[%(asctime)s] "
        "[%(levelname)s] "
        "%(message)s"
    )

    file_handler = logging.FileHandler(
        log_file,
        mode="w",
        encoding="utf-8"
    )

    file_handler.setFormatter(
        formatter
    )

    logger.addHandler(
        file_handler
    )

    return logger


# =========================================================
# XML SEARCH
# =========================================================
def get_xml_file(
    input_dir,
    config
):

    xml_file = (
        input_dir /
        config["robot_definition"]["xml_file"]
    )

    if not xml_file.exists():

        raise RuntimeError(
            f"Configured XML file not found: "
            f"{xml_file}"
        )

    return xml_file
# =========================================================
# HELPERS
# =========================================================
def parse_float(value):

    if value is None:
        return None

    return float(value)
def parse_float_list(text):

    if text is None:
        return None

    return [
        float(x)
        for x in text.split()
    ]
def extract_orientation(element):

    if "quat" in element.attrib:

        return {
            "type": "quat",
            "value": parse_float_list(
                element.get("quat")
            )
        }

    if "euler" in element.attrib:

        return {
            "type": "euler",
            "value": parse_float_list(
                element.get("euler")
            )
        }

    if "axisangle" in element.attrib:

        return {
            "type": "axisangle",
            "value": parse_float_list(
                element.get("axisangle")
            )
        }

    return None

# =========================================================
# INERTIAL
# =========================================================
def extract_inertial(body_element):

    inertial = body_element.find(
        "inertial"
    )

    if inertial is None:

        return {

            "mass": None,

            "inertia": None,

            "com_position": None,

            "com_orientation": None
        }

    return {

        "mass":
            parse_float(
                inertial.get("mass")
            ),

        "inertia":
            parse_float_list(
                inertial.get(
                    "diaginertia"
                )
            ),

        "com_position":
            parse_float_list(
                inertial.get("pos")
            ),

        "com_orientation":
            extract_orientation(
                inertial
            )
    }

# =========================================================
# BODY NAME
# =========================================================
def get_body_name(
    body_element,
    body_id
):

    name = body_element.get(
        "name"
    )

    if not name:

        name = (
            f"body_{body_id:05d}"
        )

    return name

# =========================================================
# BODY PARSER
# =========================================================
def parse_body_recursive(
    body_element,
    parent_body_id,
    parent_name,
    database
):

    global body_counter

    body_counter += 1

    body_id = body_counter

    body_name = get_body_name(
        body_element,
        body_id
    )

    inertial = extract_inertial(
        body_element
    )

    database["bodies"][
        body_name
    ] = {

        "body_id":
            body_id,

        "name":
            body_name,

        "parent_body_id":
            parent_body_id,

        "parent":
            parent_name,

        "children": [],

        "joints": [],

        "geoms": [],

        "sites": [],

        "actuators": [],

        "sensors": [],

        "pos":
            parse_float_list(
                body_element.get("pos")
            ),

        "orientation":
            extract_orientation(
                body_element
            ),

        "mass":
            inertial["mass"],

        "inertia":
            inertial["inertia"],

        "com_position":
            inertial["com_position"],

        "com_orientation":
            inertial["com_orientation"]
    }

    for child in body_element.findall(
        "body"
    ):

        child_id = parse_body_recursive(
            child,
            body_id,
            body_name,
            database
        )

        database["bodies"][
            body_name
        ]["children"].append(
            child_id
        )

    return body_id
def build_body_lookup(database):

    lookup = {}

    for body_name, body_data in database["bodies"].items():

        lookup[body_name] = body_data

    return lookup
# =========================================================
# PARSE ALL BODIES
# =========================================================
def parse_bodies(
    root,
    database
):

    worldbody = root.find(
        "worldbody"
    )

    if worldbody is None:

        raise RuntimeError(
            "worldbody not found"
        )

    for body in worldbody.findall(
        "body"
    ):

        parse_body_recursive(
            body,
            None,
            None,
            database
        )
def parse_joints(
    root,
    database
):

    global joint_counter

    for body_name, body_data in database["bodies"].items():

        body_id = body_data["body_id"]

        parent_body_id = body_data["parent_body_id"]

        if parent_body_id is None:
            continue

        xml_body = find_xml_body(
            root,
            body_name
        )

        if xml_body is None:
            continue

        for joint in xml_body.findall(
            "joint"
        ):

            joint_counter += 1

            joint_name = joint.get(
                "name",
                f"joint_{joint_counter:05d}"
            )

            joint_data = {

                "joint_id":
                    joint_counter,

                "name":
                    joint_name,

                "parent_body_id":
                    parent_body_id,

                "child_body_id":
                    body_id,

                "type":
                    joint.get(
                        "type",
                        "hinge"
                    ),

                "axis":
                    parse_float_list(
                        joint.get(
                            "axis"
                        )
                    ),

                "range":
                    parse_float_list(
                        joint.get(
                            "range"
                        )
                    ),

                "pos":
                    parse_float_list(
                        joint.get(
                            "pos"
                        )
                    ),

                "damping":
                    parse_float(
                        joint.get(
                            "damping"
                        )
                    ),

                "frictionloss":
                    parse_float(
                        joint.get(
                            "frictionloss"
                        )
                    ),

                "armature":
                    parse_float(
                        joint.get(
                            "armature"
                        )
                    )
            }

            database["joints"][
                joint_name
            ] = joint_data

            body_data[
                "joints"
            ].append(
                joint_counter
            )
def parse_meshes(
    root,
    database
):

    global mesh_counter

    asset = root.find(
        "asset"
    )

    if asset is None:
        return

    for mesh in asset.findall(
        "mesh"
    ):

        mesh_counter += 1

        mesh_name = mesh.get(
            "name",
            f"mesh_{mesh_counter:05d}"
        )

        scale = parse_float_list(
            mesh.get("scale")
        )

        if scale is None:

            scale = [
                1.0,
                1.0,
                1.0
            ]

        database["meshes"][
            mesh_name
        ] = {

            "mesh_id":
                mesh_counter,

            "name":
                mesh_name,

            "file":
                mesh.get("file"),

            "scale":
                scale
        }
def parse_geoms(
    root,
    database
):

    global geom_counter

    body_lookup = build_body_lookup(
        database
    )

    for body in root.iter("body"):

        body_name = body.get("name")

        if body_name not in body_lookup:
            continue

        body_data = body_lookup[
            body_name
        ]

        body_id = body_data[
            "body_id"
        ]

        for geom in body.findall(
            "geom"
        ):

            geom_counter += 1

            geom_name = geom.get(
                "name",
                f"geom_{geom_counter:05d}"
            )

            geom_data = {

                "geom_id":
                    geom_counter,

                "name":
                    geom_name,

                "xml_name":
                    geom.get("name"),

                "body":
                    body_name,

                "body_id":
                    body_id,

                "type":
                    geom.get("type"),

                "class":
                    geom.get("class"),

                "mesh":
                    geom.get("mesh"),

                "material":
                    geom.get("material"),

                "group":
                    geom.get("group"),

                "pos":
                    parse_float_list(
                        geom.get("pos")
                    ),

                "orientation":
                    extract_orientation(
                        geom
                    ),

                "size":
                    parse_float_list(
                        geom.get("size")
                    ),

                "density":
                    parse_float(
                        geom.get("density")
                    ),

                "mass":
                    parse_float(
                        geom.get("mass")
                    ),

                "friction":
                    parse_float_list(
                        geom.get("friction")
                    ),

                "contype":
                    geom.get("contype"),

                "conaffinity":
                    geom.get("conaffinity"),

                "rgba":
                    parse_float_list(
                        geom.get("rgba")
                    )
            }

            database["geoms"][
                geom_name
            ] = geom_data

            body_data[
                "geoms"
            ].append(
                geom_counter
            )

            body_data.setdefault(
                "geom_names",
                []
            ).append(
                geom_name
            )
def parse_sites(
    root,
    database
):

    global site_counter

    body_lookup = build_body_lookup(
        database
    )

    for body in root.iter("body"):

        body_name = body.get("name")

        if body_name not in body_lookup:
            continue

        body_data = body_lookup[
            body_name
        ]

        body_id = body_data[
            "body_id"
        ]

        for site in body.findall(
            "site"
        ):

            site_counter += 1

            site_name = site.get(
                "name",
                f"site_{site_counter:05d}"
            )

            site_data = {

                "site_id":
                    site_counter,

                "name":
                    site_name,

                "xml_name":
                    site.get("name"),

                "body":
                    body_name,

                "body_id":
                    body_id,

                "type":
                    site.get("type"),

                "group":
                    site.get("group"),

                "pos":
                    parse_float_list(
                        site.get("pos")
                    ),

                "orientation":
                    extract_orientation(
                        site
                    ),

                "size":
                    parse_float_list(
                        site.get("size")
                    ),

                "rgba":
                    parse_float_list(
                        site.get("rgba")
                    )
            }

            database["sites"][
                site_name
            ] = site_data

            body_data[
                "sites"
            ].append(
                site_counter
            )

            body_data.setdefault(
                "site_names",
                []
            ).append(
                site_name
            )
def parse_actuators(
    root,
    database
):

    global actuator_counter

    actuator_section = root.find(
        "actuator"
    )

    if actuator_section is None:
        return

    for actuator in actuator_section:

        actuator_counter += 1

        actuator_name = actuator.get(
            "name",
            f"actuator_{actuator_counter:05d}"
        )

        actuator_data = {

            "actuator_id":
                actuator_counter,

            "name":
                actuator_name,

            "xml_name":
                actuator.get("name"),

            "actuator_type":
                actuator.tag,

            "joint":
                actuator.get("joint"),

            "tendon":
                actuator.get("tendon"),

            "gear":
                parse_float_list(
                    actuator.get("gear")
                ),

            "ctrllimited":
                actuator.get("ctrllimited"),

            "ctrlrange":
                parse_float_list(
                    actuator.get("ctrlrange")
                ),

            "forcelimited":
                actuator.get("forcelimited"),

            "forcerange":
                parse_float_list(
                    actuator.get("forcerange")
                ),

            "kp":
                parse_float(
                    actuator.get("kp")
                ),

            "kv":
                parse_float(
                    actuator.get("kv")
                ),

            "dampratio":
                parse_float(
                    actuator.get("dampratio")
                ),

            "biasprm":
                parse_float_list(
                    actuator.get("biasprm")
                ),

            "gainprm":
                parse_float_list(
                    actuator.get("gainprm")
                ),

            "dynprm":
                parse_float_list(
                    actuator.get("dynprm")
                ),

            "class":
                actuator.get("class")
        }

        database["actuators"][
            actuator_name
        ] = actuator_data

        joint_name = actuator.get(
            "joint"
        )

        if (
            joint_name and
            joint_name in database["joints"]
        ):

            database["joints"][
                joint_name
            ].setdefault(
                "actuators",
                []
            ).append(
                actuator_name
            )
def parse_sensors(
    root,
    database
):

    global sensor_counter

    sensor_section = root.find(
        "sensor"
    )

    if sensor_section is None:
        return

    for sensor in sensor_section:

        sensor_counter += 1

        sensor_name = sensor.get(
            "name",
            f"sensor_{sensor_counter:05d}"
        )

        sensor_data = {

            "sensor_id":
                sensor_counter,

            "name":
                sensor_name,

            "xml_name":
                sensor.get("name"),

            "sensor_type":
                sensor.tag,

            "site":
                sensor.get("site"),

            "joint":
                sensor.get("joint"),

            "tendon":
                sensor.get("tendon"),

            "body":
                sensor.get("body"),

            "objtype":
                sensor.get("objtype"),

            "objname":
                sensor.get("objname"),

            "noise":
                parse_float(
                    sensor.get("noise")
                ),

            "cutoff":
                parse_float(
                    sensor.get("cutoff")
                ),

            "user":
                sensor.get("user")
        }

        database["sensors"][
            sensor_name
        ] = sensor_data

# Future modules:
#   parse_tendons()
#   parse_equalities()
#   parse_contacts()


# =========================================================
# BUSQUEDA DE <tendon> <equality> <contact> EN EL XML
# =========================================================
def scan_optional_sections(
    root,
    logger
):

    logger.info("")
    logger.info(
        "OPTIONAL XML SECTIONS"
    )
    logger.info(
        "---------------------"
    )

    tendon_section = root.find(
        "tendon"
    )

    if tendon_section is None:

        logger.info(
            "Tendons found: 0"
        )

    else:

        logger.info(
            f"Tendons found: "
            f"{len(list(tendon_section))}"
        )

    equality_section = root.find(
        "equality"
    )

    if equality_section is None:

        logger.info(
            "Equalities found: 0"
        )

    else:

        logger.info(
            f"Equalities found: "
            f"{len(list(equality_section))}"
        )

    contact_section = root.find(
        "contact"
    )

    if contact_section is None:

        logger.info(
            "Contact rules found: 0"
        )

    else:

        logger.info(
            f"Contact rules found: "
            f"{len(list(contact_section))}"
        )

# =========================================================
# BUILD RELATIONSHIPS
# =========================================================
def build_relationships(
    database
):

    # -----------------------------------------
    # ACTUATOR -> BODY
    # -----------------------------------------

    for actuator_name, actuator_data in database["actuators"].items():

        joint_name = actuator_data.get(
            "joint"
        )

        if (
            not joint_name or
            joint_name not in database["joints"]
        ):
            continue

        joint_data = database["joints"][
            joint_name
        ]

        child_body_id = joint_data[
            "child_body_id"
        ]

        for body_data in database["bodies"].values():

            if (
                body_data["body_id"]
                == child_body_id
            ):

                if (
                    actuator_name
                    not in body_data["actuators"]
                ):

                    body_data[
                        "actuators"
                    ].append(
                        actuator_name
                    )

                break

    # -----------------------------------------
    # SENSOR -> BODY
    # -----------------------------------------

    for sensor_name, sensor_data in database["sensors"].items():

        site_name = sensor_data.get(
            "site"
        )

        if not site_name:
            continue

        if (
            site_name
            not in database["sites"]
        ):
            continue

        body_name = database["sites"][
            site_name
        ]["body"]

        if (
            body_name
            in database["bodies"]
        ):

            if (
                sensor_name
                not in database["bodies"][
                    body_name
                ]["sensors"]
            ):

                database["bodies"][
                    body_name
                ]["sensors"].append(
                    sensor_name
                )

# =========================================================
# SAVE DATABASE
# =========================================================
def find_xml_body(
    root,
    body_name
):

    for body in root.iter(
        "body"
    ):

        if (
            body.get("name")
            == body_name
        ):
            return body

    return None
def save_database(
    database,
    output_dir,
    config
):

    output_file = (
        output_dir /
        config["step1"]["output_database"]
    )

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            database,
            f,
            indent=4,
            ensure_ascii=False
        )

# =========================================================
# MAIN
# =========================================================
def main():

    global body_counter
    global joint_counter
    global mesh_counter
    global geom_counter
    global site_counter
    global actuator_counter
    global sensor_counter

    body_counter = 0
    joint_counter = 0
    mesh_counter = 0
    geom_counter = 0
    site_counter = 0
    actuator_counter = 0
    sensor_counter = 0

    config = load_config()

    robot, input_dir, output_dir = (
        setup_paths(config)
    )

    logger = setup_logger(
        output_dir,
        config
    )

    logger.info(
        "="*80
    )

    logger.info(
        "STEP 1 - XML EXTRACTOR"
    )

    logger.info(
        "="*80
    )

    logger.info(
        f"Robot: {robot}"
    )

    logger.info(
        f"Execution time: {datetime.now()}"
    )

    xml_file = get_xml_file(
        input_dir,
        config
    )

    logger.info(
        f"XML: {xml_file}"
    )

    tree = ET.parse(
        xml_file
    )

    root = tree.getroot()

    database = {

        "metadata": {

            "robot":
                robot,

            "source_xml":
                xml_file.name,

            "generated":
                datetime.now()
                .isoformat(),

            "extractor_version":
                "1.0"
        },

        "bodies": {},

        "joints": {},

        "geoms": {},

        "sites": {},

        "actuators": {},

        "sensors": {},

        "meshes": {},

        "tendons": {},          # Falta implementar 

        "equalities": {},       # Falta implementar 

        "contacts": {}          # Falta implementar 

        
    }

    parse_bodies(
        root,
        database
    )

    parse_joints(
        root,
        database
    ) 

    parse_meshes(
        root,
        database
    )

    verify_mesh_files(
        database,
        input_dir,
        config,
        logger
    )

    parse_geoms(
        root,
        database
    )

    parse_sites(
        root,
        database
    )

    parse_actuators(
        root,
        database
    )

    parse_sensors(
        root,
        database
    )

    build_relationships(
        database
    )

    scan_optional_sections(
        root,
        logger
    )

    logger.info(
        f"Bodies extracted: "
        f"{len(database['bodies'])}"
    )

    logger.info(
        f"Joints extracted: "
        f"{len(database['joints'])}"
    )

    logger.info(
        f"Meshes extracted: "
        f"{len(database['meshes'])}"
    )

    existing_meshes = sum(
        1
        for m in database["meshes"].values()
        if m["exists"]
    )

    logger.info(
        f"Mesh files found: "
        f"{existing_meshes}"
    )

    logger.info(
        f"Geoms extracted: "
        f"{len(database['geoms'])}"
    )

    logger.info(
        f"Sites extracted: "
        f"{len(database['sites'])}"
    )

    logger.info(
        f"Actuators extracted: "
        f"{len(database['actuators'])}"
    )

    logger.info(
        f"Sensors extracted: "
        f"{len(database['sensors'])}"
    )

    save_database(
        database,
        output_dir,
        config
    )

    logger.info(
        "Database saved successfully"
    )


if __name__ == "__main__":

    main()