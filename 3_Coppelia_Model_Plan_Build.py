#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
=========================================================
GIAR - STEP 3
COPPELIA MODEL PLAN BUILD
=========================================================

Input:
    output/<robot>/1_robot_database.json
    output/<robot>/2_geom_analysis.json

Output:
    output/<robot>/3_coppelia_plan.json

Purpose:
    Build the final CoppeliaSim construction plan.
=========================================================
"""

import json
import logging

from pathlib import Path


# =========================================================
# CONFIG
# =========================================================
SCRIPT_DIR = Path(__file__).resolve().parent

def load_config():

    config_file = (
        SCRIPT_DIR /
        "config.json"
    )

    if not config_file.exists():

        raise FileNotFoundError(
            f"Config file not found:\n"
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
def get_paths(config):

    robot_name = config["robot_definition"]["robot"]

    output_dir = (
        SCRIPT_DIR /
        config["paths"]["output_root"] /
        robot_name
    )

    return {

        "database_file":
            output_dir /
            config["step1"]["output_database"],

        "analysis_file":
            output_dir /
            "2_geom_analysis.json",

        "plan_file":
            output_dir /
            "3_coppelia_plan.json",

        "log_file":
            output_dir /
            "3_Coppelia_Model_Plan_Build.log"
    }


# =========================================================
# LOGGER
# =========================================================
def setup_logger(log_file):

    logger = logging.getLogger(
        "CoppeliaPlanBuild"
    )

    logger.setLevel(
        logging.INFO
    )

    logger.handlers.clear()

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

    console_handler = logging.StreamHandler()

    console_handler.setFormatter(
        formatter
    )

    logger.addHandler(
        file_handler
    )

    logger.addHandler(
        console_handler
    )

    return logger


# =========================================================
# LOAD
# =========================================================
def load_json(filename):

    with open(
        filename,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


# =========================================================
# PLAN
# =========================================================
def create_empty_plan(robot_name):

    return {

        "robot":
            robot_name,

        "version":
            "0.2",

        "bodies":
            {}
    }

# =========================================================
# BODY
# =========================================================
def create_body_plan(
    body_name,
    body_data
):

    return {

        "body_id":
            body_data["body_id"],

        "name":
            body_name,

        "parent":
            body_data["parent"],

        "parent_body_id":
            body_data["parent_body_id"],

        "children":
            body_data["children"],

        "joints":
            [],

        "sites":
            [],

        "sensors":
            [],

        "actuators":
            body_data.get(
                "actuators",
                []
            ),

        "mass":
            body_data["mass"],

        "position":
            body_data.get(
                "pos"
            ),

        "orientation":
            body_data.get(
                "orientation"
            ),

        "center_of_mass":
            body_data["com_position"],

        "com_orientation":
            body_data.get(
                "com_orientation"
            ),

        "inertia":
            body_data["inertia"],

        "visual_meshes":
            [],

        "collision_meshes":
            [],

        "collision_geoms":
            [],

        "respondable":
            False,

        "transform_source":
            None,

        "dynamic":
            (
                body_data["mass"] > 0
            )
    }

# =========================================================
# GEOM CLASSIFICATION
# =========================================================
def enrich_sites_and_sensors(
    database,
    plan
):

    #
    # SITES
    #

    for site_name, site_data in \
            database["sites"].items():

        body_name = \
            site_data["body"]

        if (
            body_name
            not in
            plan["bodies"]
        ):
            continue

        plan["bodies"][
            body_name
        ][
            "sites"
        ].append({

            "site_id":
                site_data["site_id"],

            "name":
                site_name,

            "position":
                site_data["pos"],

            "orientation":
                site_data["orientation"],

            "size":
                site_data["size"],

            "type":
                site_data["type"]
        })

    #
    # SENSORS
    #

    for sensor_name, sensor_data in \
            database["sensors"].items():

        site_name = \
            sensor_data["site"]

        if site_name is None:
            continue

        body_name = None

        if (
            site_name
            in
            database["sites"]
        ):

            body_name = (
                database["sites"]
                [site_name]
                ["body"]
            )

        if body_name is None:
            continue

        plan["bodies"][
            body_name
        ][
            "sensors"
        ].append({

            "sensor_id":
                sensor_data["sensor_id"],

            "name":
                sensor_name,

            "sensor_type":
                sensor_data[
                    "sensor_type"
                ],

            "site":
                sensor_data["site"],

            "noise":
                sensor_data["noise"],

            "cutoff":
                sensor_data["cutoff"]
        })


# =========================================================
# JOINTS
# =========================================================
def enrich_joints(
    database,
    plan
):
    """
    Add joints to the Coppelia plan.

    Every joint is stored inside its PARENT body.

    The child body is referenced explicitly through:
        - child_body_id
        - child_body

    This greatly simplifies the Builder and all
    subsequent audit stages.
    """

    # -----------------------------------------------------
    # Build lookup table: body_id -> body name
    # -----------------------------------------------------

    body_name_by_id = {}

    for body_name, body in plan["bodies"].items():

        body_name_by_id[
            body["body_id"]
        ] = body_name

    # -----------------------------------------------------
    # Process every joint
    # -----------------------------------------------------

    for joint_name, joint_data in database["joints"].items():

        parent_body_id = joint_data["parent_body_id"]
        child_body_id = joint_data["child_body_id"]

        parent_body_name = body_name_by_id.get(
            parent_body_id
        )

        child_body_name = body_name_by_id.get(
            child_body_id
        )

        if parent_body_name is None:

            raise RuntimeError(
                f"Parent body id {parent_body_id} "
                f"not found for joint "
                f"'{joint_name}'."
            )

        if child_body_name is None:

            raise RuntimeError(
                f"Child body id {child_body_id} "
                f"not found for joint "
                f"'{joint_name}'."
            )

        # -------------------------------------------------
        # Store joint inside the parent body
        # -------------------------------------------------

        plan["bodies"][
            parent_body_name
        ][
            "joints"
        ].append({

            "joint_id":
                joint_data["joint_id"],

            "name":
                joint_name,

            "type":
                joint_data["type"],

            "axis":
                joint_data["axis"],

            "range":
                joint_data["range"],

            "position":
                joint_data.get(
                    "pos"
                ),

            "orientation":
                joint_data.get(
                    "orientation"
                ),

            "parent_body_id":
                parent_body_id,

            "child_body_id":
                child_body_id,

            "parent_body":
                parent_body_name,

            "child_body":
                child_body_name,

            "actuators":
                joint_data.get(
                    "actuators",
                    []
                )
        })


def classify_geoms(
    database,
    plan,
    logger
):

    visual_count = 0
    collision_mesh_count = 0
    collision_geom_count = 0

    primitive_types = {

        "implicit",
        "box",
        "sphere",
        "capsule",
        "cylinder",
        "ellipsoid"
    }

    for geom_name, geom in \
            database["geoms"].items():

        body_name = geom["body"]

        if body_name not in plan["bodies"]:
            continue

        geom_type = geom.get(
            "type"
        )

        if geom_type is None:
            geom_type = "implicit"

        group = str(
            geom.get(
                "group",
                "None"
            )
        )

        body_plan = (
            plan["bodies"][
                body_name
            ]
        )

        # ----------------------------------
        # VISUAL MESH
        # ----------------------------------

        if (
            geom_type == "mesh"
            and
            group == "1"
        ):

            mesh_name = geom.get(
                "mesh"
            )

            if mesh_name:

                mesh_data = database["meshes"][mesh_name]

                body_plan[
                    "visual_meshes"
                ].append({

                    "mesh_name":
                        mesh_name,

                    "mesh_id":
                        mesh_data["mesh_id"],

                    "mesh_file":
                        mesh_data["file"],

                    "absolute_file":
                        mesh_data["absolute_file"],

                    "scale":
                        mesh_data["scale"],

                    "geom":
                        geom_name
                })
                visual_count += 1

        # ----------------------------------
        # COLLISION MESH
        # ----------------------------------

        elif geom_type == "mesh":

            mesh_name = geom.get(
                "mesh"
            )

            if mesh_name:

                mesh_data = database["meshes"][mesh_name]

                body_plan[
                    "collision_meshes"
                ].append({

                    "mesh_name":
                        mesh_name,

                    "mesh_id":
                        mesh_data["mesh_id"],

                    "mesh_file":
                        mesh_data["file"],

                    "absolute_file":
                        mesh_data["absolute_file"],

                    "scale":
                        mesh_data["scale"],

                    "geom":
                        geom_name
                })

                collision_mesh_count += 1

        # ----------------------------------
        # COLLISION PRIMITIVE
        # ----------------------------------

        elif geom_type in primitive_types:

            body_plan[
                "collision_geoms"
            ].append({

                "name":
                    geom_name,

                "type":
                    geom_type,

                "position":
                    geom["pos"],

                "orientation":
                    geom["orientation"],

                "size":
                    geom["size"],

                "density":
                    geom["density"],

                "mass":
                    geom["mass"],

                "rgba":
                    geom["rgba"]
            })

            collision_geom_count += 1

    logger.info(
        f"Visual meshes: {visual_count}"
    )

    logger.info(
        f"Collision meshes: "
        f"{collision_mesh_count}"
    )

    logger.info(
        f"Collision geoms: "
        f"{collision_geom_count}"
    )


# =========================================================
# POSITION & ORIENTATION
# =========================================================
def resolve_transform_sources(
    plan
):
    """
    Determina de dónde proviene la pose
    principal de cada body.

    BODY:
        Sólo el body posee posición.

    JOINT:
        Sólo el joint posee posición.

    COMBINED:
        Ambos poseen posición útil.

    NONE:
        Ninguno posee posición.
    """

    for body_name, body in \
            plan["bodies"].items():

        #
        # BODY
        #

        body_pos = body.get(
            "position"
        )

        body_has_pose = (
            body_pos is not None
            and
            any(
                abs(v) > 1e-9
                for v in body_pos
            )
        )
        #
        # JOINTS
        #

        joint_has_pose = False

        for joint in body.get(
            "joints",
            []
        ):

            joint_pos = joint.get(
                "position"
            )

            #
            # ignorar:
            # [0,0,0]
            #

            if (
                joint_pos is not None
                and
                any(
                    abs(v) > 1e-9
                    for v in joint_pos
                )
            ):

                joint_has_pose = True
                break

        #
        # CLASIFICACIÓN
        #

        if (
            body_has_pose
            and
            joint_has_pose
        ):

            body[
                "transform_source"
            ] = "COMBINED"

        elif body_has_pose:

            body[
                "transform_source"
            ] = "BODY"

        elif joint_has_pose:

            body[
                "transform_source"
            ] = "JOINT"

        else:

            body[
                "transform_source"
            ] = "NONE"

def compute_transform(
    body
):
    """
    Genera una transformación
    ya resuelta para el Builder.
    """
    #
    # Caso NONE
    #

    if (
        body["transform_source"]
        == "NONE"
    ):

        body["transform"] = {

            "position": None,

            "orientation": None,

            "source": "NONE"
        }

        return

    #
    # BODY / JOINT / COMBINED
    #

    body_pos = (
        body.get("position")
        or [0.0, 0.0, 0.0]
    )

    body_ori = body.get(
        "orientation"
    )

    joint_pos = [
        0.0,
        0.0,
        0.0
    ]

    if len(body["joints"]) > 0:

        pos = body["joints"][0].get(
            "position"
        )

        if pos is not None:

            joint_pos = pos

    body["transform"] = {

        "position": [

            body_pos[0] + joint_pos[0],
            body_pos[1] + joint_pos[1],
            body_pos[2] + joint_pos[2]
        ],

        "orientation":
            body_ori,

        "source":
            body["transform_source"]
    }

# =========================================================
# FLAGS
# =========================================================
def compute_flags(plan):

    for body_name, body_data in \
            plan["bodies"].items():

        body_data[
            "respondable"
        ] = (

            len(
                body_data[
                    "collision_meshes"
                ]
            ) > 0

            or

            len(
                body_data[
                    "collision_geoms"
                ]
            ) > 0
        )


# =========================================================
# SAVE
# =========================================================
def save_plan(
    plan,
    filename
):

    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            plan,
            f,
            indent=4
        )


# =========================================================
# MAIN
# =========================================================
def main():

    config = load_config()

    paths = get_paths(
        config
    )

    logger = setup_logger(
        paths["log_file"]
    )

    logger.info(
        "===================================="
    )

    logger.info(
        "STEP 3 - COPPELIA PLAN BUILD"
    )

    logger.info(
        "===================================="
    )

    database = load_json(
        paths["database_file"]
    )

    plan = create_empty_plan(
        config["robot_definition"]["robot"]
    )

    for body_name, body_data in \
            database["bodies"].items():

        plan["bodies"][
            body_name
        ] = create_body_plan(
            body_name,
            body_data
        )

    enrich_joints(
        database,
        plan
    )

    enrich_sites_and_sensors(
        database,
        plan
    )

    classify_geoms(
        database,
        plan,
        logger
    )

    resolve_transform_sources(
        plan
    )

    for body in \
            plan["bodies"].values():

        compute_transform(
            body
        )

    compute_flags(
        plan
    )

    save_plan(
        plan,
        paths["plan_file"]
    )

    logger.info(
        f"Bodies processed: "
        f"{len(plan['bodies'])}"
    )

    logger.info(
        f"Plan saved:"
    )

    logger.info(
        str(
            paths["plan_file"]
        )
    )


if __name__ == "__main__":

    main()