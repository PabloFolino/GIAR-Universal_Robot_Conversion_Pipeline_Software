#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
GIAR - G1 Importer
Program : 3-1_Coppelia_Kinematics_Check.py
Version : 0.2

Purpose
-------
Prepare the infrastructure for kinematic validation.

Version 0.2
-----------
* Read config.json
* Load robot database
* Load Coppelia plan
* Generate empty validation report
============================================================
"""

import json
import logging
from pathlib import Path
from datetime import datetime


PROGRAM_NAME = "3-1_Coppelia_Kinematics_Check.py"
PROGRAM_VERSION = "0.2"


# ============================================================
# Configuration
# ============================================================
def load_config(config_file="config.json"):
    """Load configuration file."""

    with open(config_file, "r", encoding="utf-8") as f:
        return json.load(f)

# ============================================================
# Logging
# ============================================================
def setup_logging(log_file: Path, level_name: str):
    """
    Configure global logger.
    """

    level = getattr(logging, level_name.upper(), logging.INFO)

    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, mode="w", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )

# ============================================================
# JSON
# ============================================================
def load_json(filename: Path):
    """
    Load JSON file.
    """

    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)
def save_json(filename: Path, data):
    """
    Save JSON file.
    """

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )

# ============================================================
# Build Database Index
# ============================================================
def build_database_index(database):

    logging.info("")
    logging.info("============================================================")
    logging.info("Building Robot Database Index")
    logging.info("============================================================")

    model = {

        # ----------------------------------------------------
        # Collections
        # ----------------------------------------------------

        "bodies": [],
        "joints": [],
        "sites": [],

        "visual_meshes": [],
        "collision_meshes": [],
        "collision_geoms": [],

        "meshes": [],
        "meshes_by_name": {},

        # ----------------------------------------------------
        # Lookup tables
        # ----------------------------------------------------

        "bodies_by_name": {},
        "bodies_by_id": {},

        "joints_by_name": {},
        "joints_by_id": {},

        "sites_by_name": {},
        "sites_by_id": {},

        "visual_meshes_by_name": {},
        "collision_meshes_by_name": {},
        "collision_geoms_by_name": {},

        # ----------------------------------------------------
        # Hierarchy
        # ----------------------------------------------------

        "root_bodies": [],
        "parent_by_body": {},
        "children_by_body": {},

        # ----------------------------------------------------
        # Statistics
        # ----------------------------------------------------

        "statistics": {

            "bodies": 0,
            "joints": 0,
            "sites": 0,

            "visual_meshes": 0,
            "collision_meshes": 0,
            "collision_geoms": 0

        }

    }

    # ========================================================
    # Bodies
    # ========================================================

    for body_name, body in database.get("bodies", {}).items():

        model["bodies"].append(body)

        model["bodies_by_name"][body_name] = body

        body_id = body.get("body_id")

        if body_id is not None:

            model["bodies_by_id"][body_id] = body

        parent = body.get("parent")

        model["parent_by_body"][body_name] = parent

        model["children_by_body"][body_name] = body.get(
            "children",
            []
        )

        if parent is None:

            model["root_bodies"].append(body)

    # ========================================================
    # Joints
    # ========================================================

    for joint_name, joint in database.get("joints", {}).items():

        model["joints"].append(joint)

        model["joints_by_name"][joint_name] = joint

        joint_id = joint.get("joint_id")

        if joint_id is not None:

            model["joints_by_id"][joint_id] = joint

    # ========================================================
    # Sites
    # ========================================================

    for site_name, site in database.get("sites", {}).items():

        model["sites"].append(site)

        model["sites_by_name"][site_name] = site

        site_id = site.get("site_id")

        if site_id is not None:

            model["sites_by_id"][site_id] = site

    # ========================================================
    # Meshes
    # ========================================================

    for mesh_name, mesh in database.get("meshes", {}).items():

        model["meshes"].append(mesh)

        model["meshes_by_name"][mesh_name] = mesh

    # ========================================================
    # Geoms
    #
    # Build:
    #   visual_meshes
    #   collision_meshes
    #   collision_geoms
    # ========================================================

    for geom_name, geom in database.get("geoms", {}).items():

        geom["name"] = geom_name

        geom_type = geom.get("type")

        #
        # Primitive geom
        #

        if geom_type != "mesh":

            model["collision_geoms"].append(geom)

            model["collision_geoms_by_name"][geom_name] = geom

            continue

        #
        # Mesh geom
        #

        contype = str(geom.get("contype", "0"))
        conaffinity = str(geom.get("conaffinity", "0"))

        #
        # Visual mesh
        #

        if contype == "0" and conaffinity == "0":

            model["visual_meshes"].append(geom)

            model["visual_meshes_by_name"][geom_name] = geom

        #
        # Collision mesh
        #

        else:

            model["collision_meshes"].append(geom)

            model["collision_meshes_by_name"][geom_name] = geom

    # ========================================================
    # Statistics
    # ========================================================

    stats = model["statistics"]

    stats["bodies"] = len(model["bodies"])
    stats["joints"] = len(model["joints"])
    stats["sites"] = len(model["sites"])

    stats["visual_meshes"] = len(model["visual_meshes"])
    stats["collision_meshes"] = len(model["collision_meshes"])
    stats["collision_geoms"] = len(model["collision_geoms"])

    # ========================================================
    # Log
    # ========================================================

    logging.info("")
    logging.info("Robot Database Summary")
    logging.info("----------------------------------------")

    logging.info(
        "Bodies...............%d",
        stats["bodies"]
    )

    logging.info(
        "Joints...............%d",
        stats["joints"]
    )

    logging.info(
        "Sites................%d",
        stats["sites"]
    )

    logging.info(
        "Visual Meshes........%d",
        stats["visual_meshes"]
    )

    logging.info(
        "Collision Meshes.....%d",
        stats["collision_meshes"]
    )

    logging.info(
        "Collision Geoms......%d",
        stats["collision_geoms"]
    )

    logging.info(
        "Root Bodies..........%d",
        len(model["root_bodies"])
    )

    if len(model["root_bodies"]) == 1:

        logging.info(
            "Root Body............%s",
            model["root_bodies"][0]["name"]
        )

    logging.info("")
    logging.info("Robot Database Index built successfully.")

    # Agregado
    logging.info("")
    logging.info("FIRST DATABASE JOINT")

    if model["visual_meshes"]:

        logging.info("%r", model["visual_meshes"][0])

    return model
# ============================================================
# Helpers
# ============================================================
def safe_count(data, key):
    """
    Return number of elements of a JSON section.
    """

    value = data.get(key, [])

    if isinstance(value, list):
        return len(value)

    if isinstance(value, dict):
        return len(value)

    return 0

# ============================================================
# Audit helpers
# ============================================================
def create_audit(name):

    return {

        "name": name,

        "status": "NOT_EXECUTED",

        "statistics": {},

        "details": []

    }
def audit_pass(audit):

    audit["status"] = "PASS"
def audit_warning(audit):

    audit["status"] = "WARNING"
def audit_fail(audit):

    audit["status"] = "FAIL"
def add_detail(
        audit,
        code,
        message,
        **kwargs):
    """
    Add an audit detail.

    Parameters
    ----------
    audit : dict

    code : str

    message : str

    **kwargs :
        Additional identifiers.

        Examples:
            body="pelvis"
            joint="left_knee_joint"
            site="imu_in_pelvis"
            mesh="pelvis.STL"
            geom="geom_00015"
    """

    detail = {

        "code": code,
        "message": message

    }

    #
    # Add optional identifiers
    #

    for key, value in kwargs.items():

        if value is not None:

            detail[key] = value

    audit["details"].append(detail)
def audit_header(audit, title):

    logging.info("")
    logging.info(title)
    logging.info("----------------------------------------")
def compare_vectors(a, b, tolerance):

    if len(a) != len(b):
        return False

    for x, y in zip(a, b):

        if abs(x - y) > tolerance:
            return False

    return True
def compare_scalar(a, b, tolerance):
    return abs(a - b) <= tolerance
def check_reference(
        table,
        key,
        object_name,
        object_type,
        audit,
        code):
    """
    Verify that a referenced object exists.

    Parameters
    ----------
    table : dict
        Lookup table.

    key : str
        Referenced object.

    object_name : str
        Name of the object being validated.

    object_type : str
        Type of referenced object
        (body, joint, site, geom, mesh...)

    Returns
    -------
    bool
        True if reference exists.
    """

    #
    # Empty reference
    #

    if key is None:

        add_detail(
            audit,
            code,
            (
                f"{object_type.capitalize()} reference "
                f"missing for '{object_name}'."
            )
        )

        return False

    #
    # Exists ?
    #

    if key not in table:

        add_detail(
            audit,
            code,
            (
                f"{object_type.capitalize()} "
                f"'{key}' referenced by "
                f"'{object_name}' does not exist."
            )
        )

        return False

    return True
def compare_fields(
        audit,
        stats,
        code,
        object_name,
        database_object,
        plan_object,
        fields,
        error_counter,
        **detail):

    """
    Compare selected fields between two objects.
    """

    for field in fields:

        database_value = database_object.get(field)
        plan_value = plan_object.get(field)

        if database_value != plan_value:

            increment_error(
                stats,
                error_counter
            )

            add_detail(
                audit,
                code,
                (
                    f"{object_name}: "
                    f"field '{field}' differs.\n"
                    f"Database : {database_value}\n"
                    f"Plan     : {plan_value}"
                ),
                **detail
            )
# ============================================================
# Compare Joint Field-DY005
# ============================================================
def compare_joint_field(
        audit,
        stats,
        code,
        joint_name,
        field_name,
        database_joint,
        plan_joint,
        error_counter):
    """
    Compare one field between the Robot Database and the
    Coppelia Plan.

    Parameters
    ----------
    audit : dict
        Audit object.

    stats : dict
        Audit statistics.

    code : str
        Audit code (DY005, RF009, ...)

    joint_name : str

    field_name : str

    database_joint : dict

    plan_joint : dict

    error_counter : str
        Statistics counter to increment.
    """

    database_value = database_joint.get(field_name)
    plan_value = plan_joint.get(field_name)

    #
    # Equal
    #

    if database_value == plan_value:
        return

    #
    # Different
    #

    stats[error_counter] += 1

    audit["result"] = "FAIL"

    add_detail(

        audit,

        code,

        (
            f"Joint '{joint_name}' field '{field_name}' mismatch.\n"
            f"Database : {database_value}\n"
            f"Plan     : {plan_value}"
        ),

        joint=joint_name,
        field=field_name

    )
# ============================================================
# Compare Joint Vector
# ============================================================
def compare_joint_vector(
        audit,
        stats,
        code,
        joint_name,
        field_name,
        database_joint,
        plan_joint,
        error_counter,
        tolerance=1e-6):
    """
    Compare one vector field between the Robot Database
    and the Coppelia Plan.

    Parameters
    ----------
    audit : dict

    stats : dict

    code : str

    joint_name : str

    field_name : str

    database_joint : dict

    plan_joint : dict

    error_counter : str

    tolerance : float
    """

    database_value = database_joint.get(field_name)
    plan_value = plan_joint.get(field_name)

    # --------------------------------------------------------
    # Missing values
    # --------------------------------------------------------

    if database_value is None or plan_value is None:

        stats[error_counter] += 1

        audit["result"] = "FAIL"

        add_detail(

            audit,

            code,

            (
                f"Joint '{joint_name}' field "
                f"'{field_name}' is missing.\n"
                f"Database : {database_value}\n"
                f"Plan     : {plan_value}"
            ),

            joint=joint_name,
            field=field_name

        )

        return

    # --------------------------------------------------------
    # Different vector length
    # --------------------------------------------------------

    if len(database_value) != len(plan_value):

        stats[error_counter] += 1

        audit["result"] = "FAIL"

        add_detail(

            audit,

            code,

            (
                f"Joint '{joint_name}' field "
                f"'{field_name}' has different dimensions.\n"
                f"Database : {database_value}\n"
                f"Plan     : {plan_value}"
            ),

            joint=joint_name,
            field=field_name

        )

        return

    # --------------------------------------------------------
    # Compare vectors
    # --------------------------------------------------------

    if compare_vectors(
            database_value,
            plan_value,
            tolerance):

        return

    stats[error_counter] += 1

    audit["result"] = "FAIL"

    #
    # Compute differences
    #

    differences = [

        round(d - p, 9)

        for d, p in zip(
            database_value,
            plan_value
        )

    ]

    add_detail(

        audit,

        code,

        (
            f"Joint '{joint_name}' field "
            f"'{field_name}' mismatch.\n"
            f"Database    : {database_value}\n"
            f"Plan        : {plan_value}\n"
            f"Difference  : {differences}"
        ),

        joint=joint_name,
        field=field_name

    )
# ============================================================
# Compare Joint
# ============================================================
def compare_joint(
        audit,
        stats,
        joint_name,
        database_joint,
        plan_joint,
        tolerance=1e-6):
    """
    Compare one complete joint between the Robot Database
    and the Coppelia Plan.
    """

    #
    # --------------------------------------------------------
    # Scalar fields
    # --------------------------------------------------------
    #

    compare_joint_field(
        audit,
        stats,
        "DY005C",
        joint_name,
        "joint_id",
        database_joint,
        plan_joint,
        "joint_id_errors"
    )

    compare_joint_field(
        audit,
        stats,
        "DY005D",
        joint_name,
        "parent_body",
        database_joint,
        plan_joint,
        "parent_errors"
    )

    compare_joint_field(
        audit,
        stats,
        "DY005E",
        joint_name,
        "child_body",
        database_joint,
        plan_joint,
        "child_errors"
    )

    compare_joint_field(
        audit,
        stats,
        "DY005F",
        joint_name,
        "parent_body_id",
        database_joint,
        plan_joint,
        "parent_id_errors"
    )

    compare_joint_field(
        audit,
        stats,
        "DY005G",
        joint_name,
        "child_body_id",
        database_joint,
        plan_joint,
        "child_id_errors"
    )

    compare_joint_field(
        audit,
        stats,
        "DY005H",
        joint_name,
        "type",
        database_joint,
        plan_joint,
        "type_errors"
    )

    #
    # --------------------------------------------------------
    # Vector fields
    # --------------------------------------------------------
    #

    compare_joint_vector(
        audit,
        stats,
        "DY005I",
        joint_name,
        "axis",
        database_joint,
        plan_joint,
        "axis_errors",
        tolerance
    )

    compare_joint_vector(
        audit,
        stats,
        "DY005J",
        joint_name,
        "range",
        database_joint,
        plan_joint,
        "range_errors",
        tolerance
    )
# ============================================================
# Model
# ============================================================
def build_model_index(plan):
    """
    Build an indexed representation of the Coppelia plan.

    This function is the only place where the raw JSON
    structure is accessed directly.
    """

    logging.info("")
    logging.info("============================================================")
    logging.info("Building model index")
    logging.info("============================================================")

    model = {

        # Collections

        "bodies": [],
        "joints": [],
        "sites": [],

        "visual_meshes": [],
        "collision_meshes": [],
        "collision_geoms": [],

        # Fast lookup tables

        "bodies_by_name": {},
        "bodies_by_id": {},

        "joints_by_name": {},
        "joints_by_id": {},

        "sites_by_name": {},

        # Hierarchy indexes

        "parent_by_body": {},
        "children_by_body": {},

        "root_bodies": [],

        "visual_meshes_by_name": {},
        "collision_meshes_by_name": {},
        "collision_geoms_by_name": {},
        "visual_meshes_by_geom": {},
        "collision_meshes_by_geom": {},

        # Statistics

        "statistics": {

            "bodies": 0,
            "joints": 0,
            "sites": 0,

            "visual_meshes": 0,
            "collision_meshes": 0,
            "collision_geoms": 0

        }

    }

    # --------------------------------------------------------
    # Get body collection
    # --------------------------------------------------------

    bodies = plan.get("bodies")

    if bodies is None:
        raise RuntimeError("Section 'bodies' not found in Coppelia plan.")

    #
    # Convert dictionary -> list if necessary
    #
    if isinstance(bodies, dict):
        body_list = []
        for body_name, body in bodies.items():
            if "name" not in body:
                body["name"] = body_name

            body_list.append(body)
    elif isinstance(bodies, list):
        body_list = bodies
    else:
        raise TypeError("Invalid type for 'bodies'.")
    model["bodies"] = body_list

    # --------------------------------------------------------
    # Scan bodies
    # --------------------------------------------------------
    for body in body_list:

        body_name = body.get("name", "")
        body_id = body.get("body_id")

        #
        # Hierarchy
        #
        parent = body.get("parent")
        model["parent_by_body"][body_name] = parent
        model["children_by_body"][body_name] = body.get("children", [])
        if parent is None:
            model["root_bodies"].append(body)

        #
        # Body indexes
        #
        model["bodies_by_name"][body_name] = body
        if body_id is not None:
            model["bodies_by_id"][body_id] = body
        model["statistics"]["bodies"] += 1

        #
        # Joints
        #
        joints = body.get("joints", [])
        for joint in joints:
            #
            # Enriched information
            #
            logging.info("")
            logging.info("BODY LOOP........... %s", body_name)
            logging.info("JOINT BEFORE........ %r", joint)

            joint["parent_body"] = body_name

            logging.info("JOINT AFTER......... %r", joint)

            joint_name = joint.get("name", "")
            joint_id = joint.get("joint_id")
            model["joints"].append(joint)
            if joint_name:
                model["joints_by_name"][joint_name] = joint
            if joint_id is not None:
                model["joints_by_id"][joint_id] = joint
            model["statistics"]["joints"] += 1

        #
        # Sites
        #
        sites = body.get("sites", [])
        for site in sites:
            #
            # Enriched information
            #
            site["body"] = body_name
            site_name = site.get("name", "")
            model["sites"].append(site)
            if site_name:
                model["sites_by_name"][site_name] = site
            model["statistics"]["sites"] += 1

        #
        # Visual meshes
        #
        visual_meshes = body.get("visual_meshes", [])
        for visual_mesh in visual_meshes:
            mesh_name = visual_mesh.get("mesh_name", "")
            geom_name = visual_mesh.get("geom")
            model["visual_meshes"].append(visual_mesh)
            if mesh_name:
                model["visual_meshes_by_name"][mesh_name] = visual_mesh
            if geom_name:
                model["visual_meshes_by_geom"][geom_name] = visual_mesh
        model["statistics"]["visual_meshes"] += len(visual_meshes)

        #
        # Collision meshes
        #
        collision_meshes = body.get("collision_meshes", [])
        for collision_mesh in collision_meshes:
            mesh_name = collision_mesh.get("mesh_name", "")
            geom_name = collision_mesh.get("geom")
            model["collision_meshes"].append(collision_mesh)
            if mesh_name:
                model["collision_meshes_by_name"][mesh_name] = collision_mesh
            if geom_name:
                model["collision_meshes_by_geom"][geom_name] = collision_mesh
        model["statistics"]["collision_meshes"] += len(collision_meshes)


        #
        # Collision geoms
        #
        collision_geoms = body.get("collision_geoms", [])
        for collision_geom in collision_geoms:
            geom_name = collision_geom.get("name", "")
            model["collision_geoms"].append(collision_geom)
            if geom_name:
                model["collision_geoms_by_name"][geom_name] = collision_geom
        model["statistics"]["collision_geoms"] += len(collision_geoms)

    # --------------------------------------------------------
    # Resolve child body names
    # --------------------------------------------------------

    for joint in model["joints"]:

        child_body_id = joint.get("child_body_id")

        if child_body_id is None:
            continue

        child_body = model["bodies_by_id"].get(child_body_id)

        if child_body is not None:

            joint["child_body"] = child_body["name"]

    # --------------------------------------------------------
    # Log summary
    # --------------------------------------------------------

    s = model["statistics"]
    logging.info("Root Body...........%s",model["root_bodies"][0]["name"])
    logging.info("Bodies...............%d", s["bodies"])
    logging.info("Joints...............%d", s["joints"])
    logging.info("Sites................%d", s["sites"])
    logging.info("Visual Meshes........%d", s["visual_meshes"])
    logging.info("Collision Meshes.....%d", s["collision_meshes"])
    logging.info("Collision Geoms......%d", s["collision_geoms"])

    logging.info("")
    logging.info("Model index created successfully.")
   
    # --------------------------------------------------------
    # DEBUG
    # --------------------------------------------------------

    logging.info("")
    logging.info("FIRST VISUAL MESH")

    if model["visual_meshes"]:

        logging.info("%r", model["visual_meshes"][0])

    logging.info("")
    logging.info("FIRST COLLISION MESH")

    if model["collision_meshes"]:

        logging.info("%r", model["collision_meshes"][0])

    logging.info("")
    logging.info("FIRST JOINT")
    logging.info("%r", model["joints"][0])

    logging.info("")
    logging.info("FIRST SITE")
    logging.info("%r", model["sites"][0])

    logging.info("")
    logging.info("FIRST JOINT (ENRICHED)")
    logging.info("%r", model["joints"][0])

    logging.info("")
    logging.info("FIRST SITE (ENRICHED)")
    logging.info("%r", model["sites"][0])

    return model

# ============================================================
# Report
# ============================================================
def build_empty_report(robot_name,
                       database_file,
                       plan_file,
                       database
                       ):
    """
    Create the initial kinematic validation report.
    """

    report = {

        # ----------------------------------------------------
        # Program information
        # ----------------------------------------------------

        "program": {

            "name": PROGRAM_NAME,
            "version": PROGRAM_VERSION,
            "timestamp": datetime.now().isoformat(timespec="seconds")

        },

        # ----------------------------------------------------
        # Robot
        # ----------------------------------------------------

        "robot": {

            "name": robot_name

        },

        # ----------------------------------------------------
        # Input files
        # ----------------------------------------------------

        "files": {

            "robot_database": str(database_file),
            "coppelia_plan": str(plan_file)

        },

        # ----------------------------------------------------
        # Global status
        # ----------------------------------------------------

        "status": {

            "database_loaded": True,
            "plan_loaded": True,
            "validation_completed": False

        },

        # ----------------------------------------------------
        # Summary
        # ----------------------------------------------------

        "summary": {

            "total_bodies": safe_count(database, "bodies"),

            "total_joints": safe_count(database, "joints"),

            "total_sites": safe_count(database, "sites"),

            "total_actuators": safe_count(database, "actuators"),

            "total_sensors": safe_count(database, "sensors")

        },

        # ----------------------------------------------------
        # Global statistics
        # ----------------------------------------------------

        "statistics": {

            "hierarchy_errors": 0,

            "relative_frame_errors": 0,

            "world_frame_errors": 0,

            "joint_origin_errors": 0,

            "joint_axis_errors": 0,

            "maximum_position_error_mm": 0.0,

            "maximum_rotation_error_deg": 0.0

        },

        # ----------------------------------------------------
        # Audits
        # ----------------------------------------------------

        "audits": {

        },

        # ----------------------------------------------------
        # Messages
        # ----------------------------------------------------

        "warnings": [],

        "errors": []

    }

    return report

# ============================================================
# Audit 01 - Plan Integrity
# ============================================================
def audit_plan_integrity(report, model):
    """
    Audit 01

    Verify the internal consistency of the indexed model.

    Version 0.1
        * Count objects
        * Detect duplicated body IDs
        * Detect duplicated body names
    """

    logging.info("")
    logging.info("============================================================")
    logging.info("Audit 01 : Plan Integrity")
    logging.info("============================================================")

    audit = create_audit("Audit 01 - Plan Integrity")

    report["audits"]["plan_integrity"] = audit

    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    model_stats = model["statistics"]

    stats = audit["statistics"]

    stats["bodies_checked"] = model_stats["bodies"]
    stats["joints_checked"] = model_stats["joints"]
    stats["sites_checked"] = model_stats["sites"]

    stats["visual_meshes_checked"] = model_stats["visual_meshes"]
    stats["collision_meshes_checked"] = model_stats["collision_meshes"]
    stats["collision_geoms_checked"] = model_stats["collision_geoms"]

    # --------------------------------------------------------
    # Verify duplicated Body IDs and Body Names
    # --------------------------------------------------------

    duplicated = False

    body_ids = set()
    body_names = set()

    for body in model["bodies"]:

        body_name = body.get("name", "<unnamed>")
        body_id = body.get("body_id")

        #
        # Duplicate body_id
        #

        if body_id in body_ids:

            duplicated = True

            add_detail(
                audit,
                "PLAN001",
                f"Duplicated body_id ({body_id})",
                body=body_name
            )

        else:

            body_ids.add(body_id)

        #
        # Duplicate body name
        #

        if body_name in body_names:

            duplicated = True

            add_detail(
                audit,
                "PLAN002",
                f"Duplicated body name ({body_name})",
                body=body_name
            )

        else:

            body_names.add(body_name)

    # --------------------------------------------------------
    # Final result
    # --------------------------------------------------------

    if duplicated:

        audit_fail(audit)

    else:

        audit_pass(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info("")
    logging.info("Statistics")
    logging.info("----------------------------------------")

    logging.info("Bodies...............%d",
                 stats["bodies_checked"])

    logging.info("Joints...............%d",
                 stats["joints_checked"])

    logging.info("Sites................%d",
                 stats["sites_checked"])

    logging.info("Visual Meshes........%d",
                 stats["visual_meshes_checked"])

    logging.info("Collision Meshes.....%d",
                 stats["collision_meshes_checked"])

    logging.info("Collision Geoms......%d",
                 stats["collision_geoms_checked"])

    logging.info("")
    logging.info("Audit Result.........%s",
                 audit["status"])

    # --------------------------------------------------------
    # Problems
    # --------------------------------------------------------

    if audit["details"]:

        logging.info("")
        logging.info("Problems found")
        logging.info("----------------------------------------")

        for item in audit["details"]:

            if "body" in item:

                logging.info(
                    "%s : %s (%s)",
                    item["code"],
                    item["message"],
                    item["body"]
                )

            else:

                logging.info(
                    "%s : %s",
                    item["code"],
                    item["message"]
                )

    else:

        logging.info("")
        logging.info("No integrity problems found.")

# ============================================================
# Audit 02 - Kinematic Tree
# ============================================================
def audit_kinematic_tree(report, model):
    """
    Audit 02

    Verify the integrity of the kinematic tree.

    Version 0.1

        KT001 - Unique Root
    """

    logging.info("")
    logging.info("============================================================")
    logging.info("Audit 02 : Kinematic Tree")
    logging.info("============================================================")

    audit = create_audit("Audit 02 - Kinematic Tree")

    report["audits"]["kinematic_tree"] = audit

    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    stats = audit["statistics"]

    stats["bodies_checked"] = model["statistics"]["bodies"]
    stats["roots_found"] = len(model["root_bodies"])

    # --------------------------------------------------------
    # KT002 statistics
    # --------------------------------------------------------
    stats["parent_checks"] = 0
    stats["parent_errors"] = 0
    # --------------------------------------------------------
    # KT003 statistics
    # --------------------------------------------------------
    stats["children_checks"] = 0
    stats["children_errors"] = 0
    # --------------------------------------------------------
    # KT004 statistics
    # --------------------------------------------------------
    stats["consistency_checks"] = 0
    stats["consistency_errors"] = 0
    # --------------------------------------------------------
    # KT005 statistics
    # --------------------------------------------------------
    stats["child_reference_checks"] = 0
    stats["child_reference_errors"] = 0
    # --------------------------------------------------------
    # KT006 statistics
    # --------------------------------------------------------
    stats["cycle_checks"] = 0
    stats["cycle_errors"] = 0
    # --------------------------------------------------------
    # KT007 statistics
    # --------------------------------------------------------
    stats["reachable_bodies"] = 0
    stats["unreachable_bodies"] = 0
    # --------------------------------------------------------
    # KT008 statistics
    # --------------------------------------------------------
    stats["joint_checks"] = 0
    stats["joint_errors"] = 0
    # --------------------------------------------------------
    # KT009 statistics
    # --------------------------------------------------------
    stats["relation_checks"] = 0
    stats["missing_joints"] = 0
    stats["duplicated_joints"] = 0

    # --------------------------------------------------------
    # KT001 - Unique Root
    # --------------------------------------------------------
    roots = model["root_bodies"]

    if len(roots) == 0:

        add_detail(
            audit,
            "KT001",
            "No root body found."
        )

        audit_fail(audit)
    elif len(roots) > 1:

        add_detail(
            audit,
            "KT001",
            "Multiple root bodies found."
        )

        for root in roots:

            add_detail(
                audit,
                "KT001",
                f"Root body: {root}"
            )

        audit_fail(audit)
    else:
        audit_pass(audit)

    # --------------------------------------------------------
    # KT002 - Parent Exists
    # --------------------------------------------------------
    for body in model["bodies"]:

        body_name = body.get("name", "<unnamed>")
        parent = body.get("parent")

        #
        # Skip root body
        #

        if parent is None:
            continue

        stats["parent_checks"] += 1

        #
        # Parent exists?
        #

        if parent not in model["bodies_by_name"]:

            stats["parent_errors"] += 1

            add_detail(
                audit,
                "KT002",
                f"Parent body '{parent}' not found.",
                body=body_name
            )
    # --------------------------------------------------------
    # KT002 result
    # --------------------------------------------------------
    if stats["parent_errors"] > 0:
        audit_fail(audit)

    # --------------------------------------------------------
    # KT003 - Children Exist
    # --------------------------------------------------------
    for body in model["bodies"]:

        body_name = body.get("name", "<unnamed>")

        children = body.get("children", [])

        for child_id in children:

            stats["children_checks"] += 1

            if child_id not in model["bodies_by_id"]:

                stats["children_errors"] += 1

                add_detail(
                    audit,
                    "KT003",
                    f"Child body_id ({child_id}) not found.",
                    body=body_name
                )
    # --------------------------------------------------------
    # KT003 result
    # --------------------------------------------------------
    if stats["children_errors"] > 0:
        audit_fail(audit)

    # --------------------------------------------------------
    # KT004 - Parent / Child Consistency
    # --------------------------------------------------------
    for parent_body in model["bodies"]:

        parent_name = parent_body.get("name", "<unnamed>")
        parent_id = parent_body.get("body_id")

        children = parent_body.get("children", [])

        for child_id in children:

            #
            # KT003 ya verificó que exista
            #

            child = model["bodies_by_id"].get(child_id)

            if child is None:
                continue

            stats["consistency_checks"] += 1

            #
            # Parent name
            #

            if child.get("parent") != parent_name:

                stats["consistency_errors"] += 1

                add_detail(
                    audit,
                    "KT004",
                    (
                        f"Body '{child['name']}' declares "
                        f"parent '{child.get('parent')}' "
                        f"instead of '{parent_name}'."
                    ),
                    body=child["name"]
                )

            #
            # Parent body_id
            #

            if child.get("parent_body_id") != parent_id:

                stats["consistency_errors"] += 1

                add_detail(
                    audit,
                    "KT004",
                    (
                        f"Body '{child['name']}' declares "
                        f"parent_body_id={child.get('parent_body_id')} "
                        f"instead of {parent_id}."
                    ),
                    body=child["name"]
                )
    # --------------------------------------------------------
    # KT004 result
    # --------------------------------------------------------
    if stats["consistency_errors"] > 0:
        audit_fail(audit)
    
    # --------------------------------------------------------
    # KT005 - Unique Child Reference
    # --------------------------------------------------------
    child_reference_count = {}
    #
    # Count references
    #
    for parent_body in model["bodies"]:

        children = parent_body.get("children", [])

        for child_id in children:

            stats["child_reference_checks"] += 1

            child_reference_count[child_id] = (
                child_reference_count.get(child_id, 0) + 1
            )
    #
    # Verify references
    #
    for body in model["bodies"]:

        #
        # Skip root
        #

        if body.get("parent") is None:
            continue

        body_id = body.get("body_id")

        count = child_reference_count.get(body_id, 0)

        if count != 1:

            stats["child_reference_errors"] += 1

            if count == 0:

                message = (
                    f"Body '{body['name']}' "
                    "is not referenced by any parent."
                )

            else:

                message = (
                    f"Body '{body['name']}' "
                    f"is referenced {count} times."
                )

            add_detail(
                audit,
                "KT005",
                message,
                body=body["name"]
            )

    # --------------------------------------------------------
    # KT005 result
    # --------------------------------------------------------
    if stats["child_reference_errors"] > 0:

        audit_fail(audit)
    
    # --------------------------------------------------------
    # KT006 - Cycle Detection
    # --------------------------------------------------------
    for body in model["bodies"]:

        stats["cycle_checks"] += 1

        visited = set()

        current = body

        while current is not None:

            current_name = current.get("name")

            #
            # Cycle detected
            #

            if current_name in visited:

                stats["cycle_errors"] += 1

                add_detail(
                    audit,
                    "KT006",
                    f"Cycle detected involving body '{current_name}'.",
                    body=body.get("name")
                )

                break

            visited.add(current_name)

            parent_name = current.get("parent")

            if parent_name is None:
                break

            current = model["bodies_by_name"].get(parent_name)
    # --------------------------------------------------------
    # KT006 result
    # --------------------------------------------------------
    if stats["cycle_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # KT007 - Reachability
    # --------------------------------------------------------
    visited = set()
    #
    # Start from root
    #
    if len(model["root_bodies"]) == 1:

        stack = [model["root_bodies"][0]["name"]]

        while stack:

            body_name = stack.pop()

            if body_name in visited:
                continue

            visited.add(body_name)

            body = model["bodies_by_name"][body_name]

            for child_id in body.get("children", []):

                child = model["bodies_by_id"].get(child_id)

                if child is not None:

                    stack.append(
                        child["name"]
                    )
    #
    # Statistics
    #
    stats["reachable_bodies"] = len(visited)
    #
    # Verify
    #
    for body in model["bodies"]:

        body_name = body["name"]

        if body_name not in visited:

            stats["unreachable_bodies"] += 1

            add_detail(
                audit,
                "KT007",
                "Body is unreachable from root.",
                body=body_name
            )
    # --------------------------------------------------------
    # KT007 result
    # --------------------------------------------------------
    if stats["unreachable_bodies"] > 0:
        audit_fail(audit)

    # --------------------------------------------------------
    # KT008 - Joint Connectivity
    # --------------------------------------------------------
    for joint in model["joints"]:

        stats["joint_checks"] += 1

        joint_name = joint.get("name", "<unnamed>")

        parent_id = joint.get("parent_body_id")
        child_id = joint.get("child_body_id")

        #
        # Parent exists?
        #

        parent = model["bodies_by_id"].get(parent_id)

        if parent is None:

            stats["joint_errors"] += 1

            add_detail(
                audit,
                "KT008",
                f"Joint '{joint_name}' references invalid parent_body_id ({parent_id}).",
                joint=joint_name
            )

            continue

        #
        # Child exists?
        #

        child = model["bodies_by_id"].get(child_id)

        if child is None:

            stats["joint_errors"] += 1

            add_detail(
                audit,
                "KT008",
                f"Joint '{joint_name}' references invalid child_body_id ({child_id}).",
                joint=joint_name
            )

            continue

        #
        # Parent -> Child relation
        #

        if child_id not in parent.get("children", []):

            stats["joint_errors"] += 1

            add_detail(
                audit,
                "KT008",
                (
                    f"Joint '{joint_name}' connects "
                    f"'{parent['name']}' -> '{child['name']}', "
                    "but this relation does not exist in the tree."
                ),
                joint=joint_name
            )
    # --------------------------------------------------------
    # KT008 result
    # --------------------------------------------------------
    if stats["joint_errors"] > 0:
        audit_fail(audit)

    # --------------------------------------------------------
    # KT009 - Joint Completeness
    # --------------------------------------------------------
    joint_relations = {}

    for joint in model["joints"]:

        key = (
            joint.get("parent_body_id"),
            joint.get("child_body_id")
        )

        joint_relations.setdefault(
            key,
            []
        ).append(joint)
    #
    # Verify every tree relation
    #
    for parent in model["bodies"]:

        parent_id = parent.get("body_id")

        for child_id in parent.get("children", []):

            stats["relation_checks"] += 1

            key = (parent_id, child_id)

            joints = joint_relations.get(key, [])

            #
            # Missing joint
            #

            if len(joints) == 0:

                stats["missing_joints"] += 1

                add_detail(
                    audit,
                    "KT009",
                    (
                        f"No joint found for relation "
                        f"{parent['name']} -> {child_id}."
                    ),
                    body=parent["name"]
                )

            #
            # Duplicated joints
            #

            elif len(joints) > 1:

                stats["duplicated_joints"] += 1

                add_detail(
                    audit,
                    "KT009",
                    (
                        f"{len(joints)} joints found for relation "
                        f"{parent['name']} -> {child_id}."
                    ),
                    body=parent["name"]
                )
    # --------------------------------------------------------
    # KT009 result
    # --------------------------------------------------------
    if (
        stats["missing_joints"] > 0
        or
        stats["duplicated_joints"] > 0
    ):
        audit_fail(audit)


    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info("")
    logging.info("KT001 - Unique Root")
    logging.info("----------------------------------------")

    logging.info("Bodies Checked......%d",
                 stats["bodies_checked"])

    logging.info("Roots Found.........%d",
                 stats["roots_found"])

    if len(roots) == 1:

        logging.info("Root Body...........%s",
                     roots[0]['name'])

    logging.info("")
    logging.info("Audit Result........%s",
                 audit["status"])

    # **********   KT002 ************************
    logging.info("")
    logging.info("KT002 - Parent Exists")
    logging.info("----------------------------------------")
    logging.info(
        "Bodies Checked......%d",
        stats["parent_checks"]
    )
    logging.info(
        "Errors..............%d",
        stats["parent_errors"]
    )
    if stats["parent_errors"]:
        logging.info("")

    # **********   KT003 ************************
    audit_header(audit, "KT003 - Children Exist")
    logging.info(
        "Children Checked...%d",
        stats["children_checks"]
    )
    logging.info(
        "Errors.............%d",
        stats["children_errors"]
    )

    # **********   KT004 ************************
    audit_header(audit, "KT004 - Parent / Child Consistency")
    logging.info(
        "Relations Checked..%d",
        stats["consistency_checks"]
    )
    logging.info(
        "Errors.............%d",
        stats["consistency_errors"]
    )
    # **********   KT005 ************************
    audit_header(audit, "KT005 - Unique Child Reference")
    logging.info(
        "References Checked.%d",
        stats["child_reference_checks"]
    )
    logging.info(
        "Errors.............%d",
        stats["child_reference_errors"]
    )
    # **********   KT006 ************************
    audit_header(audit, "KT006 - Cycle Detection")
    logging.info(
        "Bodies Checked.....%d",
        stats["cycle_checks"]
    )
    logging.info(
        "Cycles Found.......%d",
        stats["cycle_errors"]
    )

    # **********   KT007 ************************
    audit_header(audit, "KT007 - Reachability")
    logging.info(
        "Reachable Bodies...%d",
        stats["reachable_bodies"]
    )
    logging.info(
        "Unreachable........%d",
        stats["unreachable_bodies"]
    )

    # **********   KT008 ************************
    audit_header(audit, "KT008 - Joint Connectivity")
    logging.info(
        "Joints Checked....%d",
        stats["joint_checks"]
    )
    logging.info(
        "Errors............%d",
        stats["joint_errors"]
    )

    # **********   KT009 ************************
    audit_header(audit, "KT009 - Joint Completeness")
    logging.info(
        "Relations Checked.%d",
        stats["relation_checks"]
    )
    logging.info(
        "Missing Joints....%d",
        stats["missing_joints"]
    )
    logging.info(
        "Duplicated........%d",
        stats["duplicated_joints"]
    )

    # --------------------------------------------------------
    # Problems
    # --------------------------------------------------------

    if audit["details"]:

        logging.info("")
        logging.info("Problems found")
        logging.info("----------------------------------------")

        for item in audit["details"]:

            logging.info(
                "%s : %s",
                item["code"],
                item["message"]
            )

    else:

        logging.info("")
        logging.info("Kinematic Tree passed successfully.")

# ============================================================
# Audit 03 - Relative Frames
# ============================================================
# ============================================================
# RF001 - Body Position
# ============================================================
def audit_rf001_body_position(
        audit,
        database_model,
        model,
        tolerance):
    
    logging.info("")
    logging.info("RF001 - Body Position")
    logging.info("----------------------------------------")

    stats = audit["statistics"]
   
    stats["body_position_checks"] = 0
    stats["missing_bodies"] = 0
    stats["body_position_errors"] = 0

    # --------------------------------------------------------
    # Compare every body
    # --------------------------------------------------------

    for body_name, database_body in database_model["bodies_by_name"].items():

        stats["body_position_checks"] += 1

        #
        # Body exists ?
        #

        plan_body = model["bodies_by_name"].get(body_name)

        if plan_body is None:

            stats["missing_bodies"] += 1
            stats["body_position_errors"] += 1

            add_detail(
                audit,
                "RF001",
                f"Body '{body_name}' not found in Coppelia plan.",
                body=body_name
            )

            continue

        #
        # Position
        #
        # MuJoCo default:
        # if "pos" is omitted (or null), the relative position is [0,0,0]
        #

        database_position = database_body.get("pos")
        plan_position = plan_body.get("position")

        #
        # Both omitted -> equivalent to [0,0,0]
        #

        if database_position is None and plan_position is None:

            database_position = [0.0, 0.0, 0.0]
            plan_position = [0.0, 0.0, 0.0]

        #
        # Database missing
        #

        elif database_position is None:

            stats["body_position_errors"] += 1

            add_detail(
                audit,
                "RF001",
                f"Database position missing for '{body_name}'.",
                body=body_name
            )

            continue

        #
        # Plan missing
        #

        elif plan_position is None:

            stats["body_position_errors"] += 1

            add_detail(
                audit,
                "RF001",
                f"Plan position missing for '{body_name}'.",
                body=body_name
            )

            continue

        #
        # Vector size
        #

        if len(database_position) != 3 or len(plan_position) != 3:

            stats["body_position_errors"] += 1

            add_detail(
                audit,
                "RF001",
                f"Invalid position vector size for body '{body_name}'.",
                body=body_name
            )

            continue

        #
        # Compare
        #

        if not compare_vectors(
                database_position,
                plan_position,
                tolerance):

            stats["body_position_errors"] += 1

            dx = plan_position[0] - database_position[0]
            dy = plan_position[1] - database_position[1]
            dz = plan_position[2] - database_position[2]

            add_detail(
                audit,
                "RF001",
                (
                    f"Body '{body_name}' position mismatch.\n"
                    f"Database : {database_position}\n"
                    f"Plan     : {plan_position}\n"
                    f"Delta    : [{dx:.12f}, {dy:.12f}, {dz:.12f}]"
                ),
                body=body_name
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["body_position_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info(
        "Bodies Checked.....%d",
        stats["body_position_checks"]
    )

    logging.info(
        "Missing Bodies.....%d",
        stats["missing_bodies"]
    )

    logging.info(
        "Differences........%d",
        stats["body_position_errors"]
    )

    if stats["body_position_errors"] == 0:

        logging.info("Result.............PASS")

    else:

        logging.info("Result.............FAIL")

        logging.info("")

        for detail in audit["details"]:

            if detail["code"] == "RF001":

                logging.info(
                    "%s : %s",
                    detail["code"],
                    detail["message"]
                )
# --------------------------------------------------------
# Relative Frame Status
# --------------------------------------------------------
def rf_status(errors):
    if errors == 0:
        return "PASS"
    return "FAIL"
# ============================================================
# Get Orientation Quaternion
# ============================================================
def get_body_quaternion(body):

    orientation = body.get("orientation")

    #
    # MuJoCo default orientation
    #

    if orientation is None:

        return [1.0, 0.0, 0.0, 0.0]

    return orientation.get(
        "value",
        [1.0, 0.0, 0.0, 0.0]
    )
# ============================================================
# RF002 - Body Orientation
# ============================================================
def audit_rf002_body_orientation(
        audit,
        database_model,
        model,
        tolerance):

    logging.info("")
    logging.info("RF002 - Body Orientation")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["body_orientation_checks"] = 0
    stats["body_orientation_errors"] = 0
    stats["missing_orientations"] = 0

    # --------------------------------------------------------
    # Compare every body
    # --------------------------------------------------------

    for body_name, database_body in database_model["bodies_by_name"].items():

        stats["body_orientation_checks"] += 1

        #
        # Body exists ?
        #

        plan_body = model["bodies_by_name"].get(body_name)

        if plan_body is None:

            continue

        #
        # Read orientations
        #

        database_orientation = database_body.get("orientation")
        plan_orientation = plan_body.get("orientation")

        #
        # MuJoCo default orientation
        #
        # If orientation is omitted in BOTH models,
        # assume identity quaternion.
        #

        if database_orientation is None and plan_orientation is None:

            database_quat = [1.0, 0.0, 0.0, 0.0]
            plan_quat = [1.0, 0.0, 0.0, 0.0]

        #
        # Database missing
        #

        elif database_orientation is None:

            stats["missing_orientations"] += 1
            stats["body_orientation_errors"] += 1

            add_detail(
                audit,
                "RF002",
                f"Database orientation missing for body '{body_name}'.",
                body=body_name
            )

            continue

        #
        # Plan missing
        #

        elif plan_orientation is None:

            stats["missing_orientations"] += 1
            stats["body_orientation_errors"] += 1

            add_detail(
                audit,
                "RF002",
                f"Plan orientation missing for body '{body_name}'.",
                body=body_name
            )

            continue

        #
        # Both orientations exist
        #

        else:

            #
            # Expected format:
            #
            # {
            #     "type": "...",
            #     "value": [...]
            # }
            #

            database_quat = database_orientation.get("value")
            plan_quat = plan_orientation.get("value")

            if database_quat is None or plan_quat is None:

                stats["body_orientation_errors"] += 1

                add_detail(
                    audit,
                    "RF002",
                    f"Invalid orientation format for body '{body_name}'.",
                    body=body_name
                )

                continue

        #
        # Validate quaternion size
        #

        if len(database_quat) != 4 or len(plan_quat) != 4:

            stats["body_orientation_errors"] += 1

            add_detail(
                audit,
                "RF002",
                f"Invalid quaternion size for body '{body_name}'.",
                body=body_name
            )

            continue

        #
        # Compare
        #

        if not compare_vectors(
                database_quat,
                plan_quat,
                tolerance):

            stats["body_orientation_errors"] += 1

            add_detail(
                audit,
                "RF002",
                (
                    f"Body '{body_name}' orientation mismatch.\n"
                    f"Database : {database_quat}\n"
                    f"Plan     : {plan_quat}"
                ),
                body=body_name
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["body_orientation_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info(
        "Bodies Checked.....%d",
        stats["body_orientation_checks"]
    )

    logging.info(
        "Missing............%d",
        stats["missing_orientations"]
    )

    logging.info(
        "Differences........%d",
        stats["body_orientation_errors"]
    )

    if stats["body_orientation_errors"] == 0:

        logging.info("Result.............PASS")

    else:

        logging.info("Result.............FAIL")

        logging.info("")

        for detail in audit["details"]:

            if detail["code"] == "RF002":

                logging.info(
                    "%s : %s",
                    detail["code"],
                    detail["message"]
                )
# ============================================================
# RF003 - Joint Position
# ============================================================
def audit_rf003_joint_position(
        audit,
        database_model,
        model,
        tolerance):

    logging.info("")
    logging.info("RF003 - Joint Position")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["joint_position_checks"] = 0
    stats["missing_joints"] = 0
    stats["joint_position_errors"] = 0

    # --------------------------------------------------------
    # Compare every joint
    # --------------------------------------------------------

    for joint_name, database_joint in database_model["joints_by_name"].items():

        stats["joint_position_checks"] += 1

        #
        # Joint exists ?
        #

        plan_joint = model["joints_by_name"].get(joint_name)

        if plan_joint is None:

            stats["missing_joints"] += 1
            stats["joint_position_errors"] += 1

            add_detail(
                audit,
                "RF003",
                f"Joint '{joint_name}' not found in Coppelia plan.",
                joint=joint_name
            )

            continue

        #
        # Position
        #
        # MuJoCo default:
        # if "pos" is omitted, the joint position is [0,0,0]
        #

        database_position = database_joint.get("pos")
        plan_position = plan_joint.get("position")

        #
        # Both omitted
        #

        if database_position is None and plan_position is None:

            database_position = [0.0, 0.0, 0.0]
            plan_position = [0.0, 0.0, 0.0]

        #
        # Database missing
        #

        elif database_position is None:

            stats["joint_position_errors"] += 1

            add_detail(
                audit,
                "RF003",
                f"Database position missing for joint '{joint_name}'.",
                joint=joint_name
            )

            continue

        #
        # Plan missing
        #

        elif plan_position is None:

            stats["joint_position_errors"] += 1

            add_detail(
                audit,
                "RF003",
                f"Plan position missing for joint '{joint_name}'.",
                joint=joint_name
            )

            continue

        #
        # Vector size
        #

        if len(database_position) != 3 or len(plan_position) != 3:

            stats["joint_position_errors"] += 1

            add_detail(
                audit,
                "RF003",
                f"Invalid position vector size for joint '{joint_name}'.",
                joint=joint_name
            )

            continue

        #
        # Compare
        #

        if not compare_vectors(
                database_position,
                plan_position,
                tolerance):

            stats["joint_position_errors"] += 1

            dx = plan_position[0] - database_position[0]
            dy = plan_position[1] - database_position[1]
            dz = plan_position[2] - database_position[2]

            add_detail(
                audit,
                "RF003",
                (
                    f"Joint '{joint_name}' position mismatch.\n"
                    f"Database : {database_position}\n"
                    f"Plan     : {plan_position}\n"
                    f"Delta    : [{dx:.12f}, {dy:.12f}, {dz:.12f}]"
                ),
                joint=joint_name
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["joint_position_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info(
        "Joints Checked.....%d",
        stats["joint_position_checks"]
    )

    logging.info(
        "Missing............%d",
        stats["missing_joints"]
    )

    logging.info(
        "Differences........%d",
        stats["joint_position_errors"]
    )

    if stats["joint_position_errors"] == 0:

        logging.info("Result.............PASS")

    else:

        logging.info("Result.............FAIL")

        logging.info("")

        for detail in audit["details"]:

            if detail["code"] == "RF003":

                logging.info(
                    "%s : %s",
                    detail["code"],
                    detail["message"]
                )
# ============================================================
# RF004 - Joint Orientation
# ============================================================
def audit_rf004_joint_orientation(
        audit,
        database_model,
        model,
        tolerance):

    logging.info("")
    logging.info("RF004 - Joint Orientation")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["joint_orientation_checks"] = 0
    stats["joint_orientation_errors"] = 0
    stats["missing_joint_orientations"] = 0

    # --------------------------------------------------------
    # Compare every joint
    # --------------------------------------------------------

    for joint_name, database_joint in database_model["joints_by_name"].items():

        stats["joint_orientation_checks"] += 1

        #
        # Joint exists ?
        #

        plan_joint = model["joints_by_name"].get(joint_name)

        if plan_joint is None:

            continue

        #
        # Orientation
        #

        database_orientation = database_joint.get("orientation")
        plan_orientation = plan_joint.get("orientation")

        #
        # MuJoCo default:
        # If both orientations are omitted,
        # use identity quaternion.
        #

        if database_orientation is None and plan_orientation is None:

            database_quat = [1.0, 0.0, 0.0, 0.0]
            plan_quat = [1.0, 0.0, 0.0, 0.0]

        #
        # Database missing
        #

        elif database_orientation is None:

            stats["missing_joint_orientations"] += 1
            stats["joint_orientation_errors"] += 1

            add_detail(
                audit,
                "RF004",
                f"Database orientation missing for joint '{joint_name}'.",
                joint=joint_name
            )

            continue

        #
        # Plan missing
        #

        elif plan_orientation is None:

            stats["missing_joint_orientations"] += 1
            stats["joint_orientation_errors"] += 1

            add_detail(
                audit,
                "RF004",
                f"Plan orientation missing for joint '{joint_name}'.",
                joint=joint_name
            )

            continue

        #
        # Both orientations exist
        #

        else:

            database_quat = database_orientation.get("value")
            plan_quat = plan_orientation.get("value")

            if database_quat is None or plan_quat is None:

                stats["joint_orientation_errors"] += 1

                add_detail(
                    audit,
                    "RF004",
                    f"Invalid orientation format for joint '{joint_name}'.",
                    joint=joint_name
                )

                continue

        #
        # Validate quaternion
        #

        if len(database_quat) != 4 or len(plan_quat) != 4:

            stats["joint_orientation_errors"] += 1

            add_detail(
                audit,
                "RF004",
                f"Invalid quaternion size for joint '{joint_name}'.",
                joint=joint_name
            )

            continue

        #
        # Compare
        #

        if not compare_vectors(
                database_quat,
                plan_quat,
                tolerance):

            stats["joint_orientation_errors"] += 1

            add_detail(
                audit,
                "RF004",
                (
                    f"Joint '{joint_name}' orientation mismatch.\n"
                    f"Database : {database_quat}\n"
                    f"Plan     : {plan_quat}"
                ),
                joint=joint_name
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["joint_orientation_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info(
        "Joints Checked.....%d",
        stats["joint_orientation_checks"]
    )

    logging.info(
        "Missing............%d",
        stats["missing_joint_orientations"]
    )

    logging.info(
        "Differences........%d",
        stats["joint_orientation_errors"]
    )

    if stats["joint_orientation_errors"] == 0:

        logging.info(
            "Result.............PASS"
        )

    else:

        logging.info(
            "Result.............FAIL"
        )

        logging.info("")

        for detail in audit["details"]:

            if detail["code"] == "RF004":

                logging.info(
                    "%s : %s",
                    detail["code"],
                    detail["message"]
                )
# ============================================================
# RF005 - Site Position
# ============================================================
def audit_rf005_site_position(
        audit,
        database_model,
        model,
        tolerance):

    logging.info("")
    logging.info("RF005 - Site Position")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["site_position_checks"] = 0
    stats["missing_sites"] = 0
    stats["site_position_errors"] = 0

    # --------------------------------------------------------
    # Compare every site
    # --------------------------------------------------------

    for site_name, database_site in database_model["sites_by_name"].items():

        stats["site_position_checks"] += 1

        #
        # Site exists ?
        #

        plan_site = model["sites_by_name"].get(site_name)

        if plan_site is None:

            stats["missing_sites"] += 1
            stats["site_position_errors"] += 1

            add_detail(
                audit,
                "RF005",
                f"Site '{site_name}' not found in Coppelia plan.",
                site=site_name
            )

            continue

        #
        # Position
        #

        database_position = database_site.get("pos")
        plan_position = plan_site.get("position")

        #
        # MuJoCo default
        #

        if database_position is None and plan_position is None:

            database_position = [0.0, 0.0, 0.0]
            plan_position = [0.0, 0.0, 0.0]

        elif database_position is None:

            stats["site_position_errors"] += 1

            add_detail(
                audit,
                "RF005",
                f"Database position missing for site '{site_name}'.",
                site=site_name
            )

            continue

        elif plan_position is None:

            stats["site_position_errors"] += 1

            add_detail(
                audit,
                "RF005",
                f"Plan position missing for site '{site_name}'.",
                site=site_name
            )

            continue

        #
        # Validate vector
        #

        if len(database_position) != 3 or len(plan_position) != 3:

            stats["site_position_errors"] += 1

            add_detail(
                audit,
                "RF005",
                f"Invalid position vector for site '{site_name}'.",
                site=site_name
            )

            continue

        #
        # Compare
        #

        if not compare_vectors(
                database_position,
                plan_position,
                tolerance):

            stats["site_position_errors"] += 1

            dx = plan_position[0] - database_position[0]
            dy = plan_position[1] - database_position[1]
            dz = plan_position[2] - database_position[2]

            add_detail(
                audit,
                "RF005",
                (
                    f"Site '{site_name}' position mismatch.\n"
                    f"Database : {database_position}\n"
                    f"Plan     : {plan_position}\n"
                    f"Delta    : [{dx:.12f}, {dy:.12f}, {dz:.12f}]"
                ),
                site=site_name
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["site_position_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info(
        "Sites Checked......%d",
        stats["site_position_checks"]
    )

    logging.info(
        "Missing............%d",
        stats["missing_sites"]
    )

    logging.info(
        "Differences........%d",
        stats["site_position_errors"]
    )

    if stats["site_position_errors"] == 0:

        logging.info(
            "Result.............PASS"
        )

    else:

        logging.info(
            "Result.............FAIL"
        )

        logging.info("")

        for detail in audit["details"]:

            if detail["code"] == "RF005":

                logging.info(
                    "%s : %s",
                    detail["code"],
                    detail["message"]
                )
# ============================================================
# RF006 - Site Orientation
# ============================================================
def audit_rf006_site_orientation(
        audit,
        database_model,
        model,
        tolerance):

    logging.info("")
    logging.info("RF006 - Site Orientation")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["site_orientation_checks"] = 0
    stats["missing_site_orientations"] = 0
    stats["site_orientation_errors"] = 0

    # --------------------------------------------------------
    # Compare every site
    # --------------------------------------------------------

    for site_name, database_site in database_model["sites_by_name"].items():

        stats["site_orientation_checks"] += 1

        #
        # Site exists ?
        #

        plan_site = model["sites_by_name"].get(site_name)

        if plan_site is None:

            continue

        #
        # Orientation
        #

        database_orientation = database_site.get("orientation")
        plan_orientation = plan_site.get("orientation")

        #
        # MuJoCo default orientation:
        # if omitted in BOTH models -> identity quaternion
        #

        if database_orientation is None and plan_orientation is None:

            database_quat = [1.0, 0.0, 0.0, 0.0]
            plan_quat = [1.0, 0.0, 0.0, 0.0]

        #
        # Database missing
        #

        elif database_orientation is None:

            stats["missing_site_orientations"] += 1
            stats["site_orientation_errors"] += 1

            add_detail(
                audit,
                "RF006",
                f"Database orientation missing for site '{site_name}'.",
                site=site_name
            )

            continue

        #
        # Plan missing
        #

        elif plan_orientation is None:

            stats["missing_site_orientations"] += 1
            stats["site_orientation_errors"] += 1

            add_detail(
                audit,
                "RF006",
                f"Plan orientation missing for site '{site_name}'.",
                site=site_name
            )

            continue

        #
        # Both orientations exist
        #

        else:

            #
            # Expected format:
            #
            # {
            #     "type": "...",
            #     "value": [...]
            # }
            #

            database_quat = database_orientation.get("value")
            plan_quat = plan_orientation.get("value")

            if database_quat is None or plan_quat is None:

                stats["site_orientation_errors"] += 1

                add_detail(
                    audit,
                    "RF006",
                    f"Invalid orientation format for site '{site_name}'.",
                    site=site_name
                )

                continue

        #
        # Validate quaternion size
        #

        if len(database_quat) != 4 or len(plan_quat) != 4:

            stats["site_orientation_errors"] += 1

            add_detail(
                audit,
                "RF006",
                f"Invalid quaternion size for site '{site_name}'.",
                site=site_name
            )

            continue

        #
        # Compare
        #

        if not compare_vectors(
                database_quat,
                plan_quat,
                tolerance):

            stats["site_orientation_errors"] += 1

            add_detail(
                audit,
                "RF006",
                (
                    f"Site '{site_name}' orientation mismatch.\n"
                    f"Database : {database_quat}\n"
                    f"Plan     : {plan_quat}"
                ),
                site=site_name
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["site_orientation_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info(
        "Sites Checked......%d",
        stats["site_orientation_checks"]
    )

    logging.info(
        "Missing............%d",
        stats["missing_site_orientations"]
    )

    logging.info(
        "Differences........%d",
        stats["site_orientation_errors"]
    )

    if stats["site_orientation_errors"] == 0:

        logging.info("Result.............PASS")

    else:

        logging.info("Result.............FAIL")

        logging.info("")

        for detail in audit["details"]:

            if detail["code"] == "RF006":

                logging.info(
                    "%s : %s",
                    detail["code"],
                    detail["message"]
                )
# ============================================================
# RF007 - Visual Mesh Integrity
# ============================================================
def audit_rf007_visual_mesh_integrity(
        audit,
        database_model,
        model):

    logging.info("")
    logging.info("RF007 - Visual Mesh Integrity")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["visual_mesh_checks"] = 0
    stats["missing_visual_meshes"] = 0
    stats["visual_mesh_errors"] = 0

    # --------------------------------------------------------
    # Compare every visual mesh
    # --------------------------------------------------------

    for geom_name, database_mesh in \
            database_model["visual_meshes_by_name"].items():

        stats["visual_mesh_checks"] += 1

        #
        # Locate mesh using geom name
        #

        plan_mesh = model["visual_meshes_by_geom"].get(
            geom_name
        )

        if plan_mesh is None:

            stats["missing_visual_meshes"] += 1
            stats["visual_mesh_errors"] += 1

            add_detail(
                audit,
                "RF007",
                f"Visual mesh '{geom_name}' not found."
            )

            continue

        #
        # Mesh name
        #

        if database_mesh.get("mesh") != plan_mesh.get("mesh_name"):

            stats["visual_mesh_errors"] += 1

            add_detail(
                audit,
                "RF007",
                (
                    f"Mesh name mismatch for '{geom_name}'.\n"
                    f"Database : {database_mesh.get('mesh')}\n"
                    f"Plan     : {plan_mesh.get('mesh_name')}"
                )
            )

        #
        # Mesh id
        #

        database_mesh_id = None

        mesh_name = database_mesh.get("mesh")

        if mesh_name in database_model["meshes_by_name"]:

            database_mesh_id = \
                database_model["meshes_by_name"][mesh_name]["mesh_id"]

        if database_mesh_id != plan_mesh.get("mesh_id"):

            stats["visual_mesh_errors"] += 1

            add_detail(
                audit,
                "RF007",
                (
                    f"Mesh id mismatch for '{geom_name}'.\n"
                    f"Database : {database_mesh_id}\n"
                    f"Plan     : {plan_mesh.get('mesh_id')}"
                )
            )

        #
        # Mesh file
        #

        database_mesh_file = None

        if mesh_name in database_model["meshes_by_name"]:

            database_mesh_file = \
                database_model["meshes_by_name"][mesh_name]["file"]

        if database_mesh_file != plan_mesh.get("mesh_file"):

            stats["visual_mesh_errors"] += 1

            add_detail(
                audit,
                "RF007",
                (
                    f"Mesh file mismatch for '{geom_name}'.\n"
                    f"Database : {database_mesh_file}\n"
                    f"Plan     : {plan_mesh.get('mesh_file')}"
                )
            )

        #
        # Scale
        #

        database_scale = None

        if mesh_name in database_model["meshes_by_name"]:

            database_scale = \
                database_model["meshes_by_name"][mesh_name]["scale"]

        plan_scale = plan_mesh.get("scale")

        if database_scale != plan_scale:

            stats["visual_mesh_errors"] += 1

            add_detail(
                audit,
                "RF007",
                (
                    f"Scale mismatch for '{geom_name}'.\n"
                    f"Database : {database_scale}\n"
                    f"Plan     : {plan_scale}"
                )
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["visual_mesh_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info(
        "Meshes Checked.....%d",
        stats["visual_mesh_checks"]
    )

    logging.info(
        "Missing............%d",
        stats["missing_visual_meshes"]
    )

    logging.info(
        "Differences........%d",
        stats["visual_mesh_errors"]
    )

    if stats["visual_mesh_errors"] == 0:

        logging.info("Result.............PASS")

    else:

        logging.info("Result.............FAIL")

        logging.info("")

        for detail in audit["details"]:

            if detail["code"] == "RF007":

                logging.info(
                    "%s : %s",
                    detail["code"],
                    detail["message"]
                )
# ============================================================
# RF008 - Collision Meshes
# ============================================================
def audit_rf008_collision_meshes(
        audit,
        database_model,
        model):

    logging.info("")
    logging.info("RF008 - Collision Meshes")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["collision_mesh_checks"] = 0
    stats["missing_collision_meshes"] = 0
    stats["collision_mesh_errors"] = 0

    # --------------------------------------------------------
    # Compare every collision mesh
    # --------------------------------------------------------

    for geom_name, database_mesh in \
            database_model["collision_meshes_by_name"].items():

        stats["collision_mesh_checks"] += 1

        #
        # Locate mesh using geom name
        #

        plan_mesh = model["collision_meshes_by_geom"].get(
            geom_name
        )

        if plan_mesh is None:

            stats["missing_collision_meshes"] += 1
            stats["collision_mesh_errors"] += 1

            add_detail(
                audit,
                "RF008",
                f"Collision mesh '{geom_name}' not found."
            )

            continue

        #
        # Mesh name
        #

        database_mesh_name = database_mesh.get("mesh")
        plan_mesh_name = plan_mesh.get("mesh_name")

        if database_mesh_name != plan_mesh_name:

            stats["collision_mesh_errors"] += 1

            add_detail(
                audit,
                "RF008",
                (
                    f"Mesh name mismatch for '{geom_name}'.\n"
                    f"Database : {database_mesh_name}\n"
                    f"Plan     : {plan_mesh_name}"
                )
            )

        #
        # Mesh ID
        #

        database_mesh_id = None

        mesh_info = database_model["meshes_by_name"].get(
            database_mesh_name
        )

        if mesh_info is not None:

            database_mesh_id = mesh_info.get("mesh_id")

        plan_mesh_id = plan_mesh.get("mesh_id")

        if database_mesh_id != plan_mesh_id:

            stats["collision_mesh_errors"] += 1

            add_detail(
                audit,
                "RF008",
                (
                    f"Mesh ID mismatch for '{geom_name}'.\n"
                    f"Database : {database_mesh_id}\n"
                    f"Plan     : {plan_mesh_id}"
                )
            )
        #
        # Mesh file
        #

        database_mesh_file = None

        if mesh_info is not None:

            database_mesh_file = mesh_info.get("file")

        plan_mesh_file = plan_mesh.get("mesh_file")

        if database_mesh_file != plan_mesh_file:

            stats["collision_mesh_errors"] += 1

            add_detail(
                audit,
                "RF008",
                (
                    f"Mesh file mismatch for '{geom_name}'.\n"
                    f"Database : {database_mesh_file}\n"
                    f"Plan     : {plan_mesh_file}"
                )
            )

        #
        # Scale
        #

        database_scale = None

        if mesh_info is not None:

            database_scale = mesh_info.get("scale")

        plan_scale = plan_mesh.get("scale")

        if database_scale is None:
            database_scale = [1.0, 1.0, 1.0]

        if plan_scale is None:
            plan_scale = [1.0, 1.0, 1.0]

        if not compare_vectors(
                database_scale,
                plan_scale,
                1e-9):

            stats["collision_mesh_errors"] += 1

            add_detail(
                audit,
                "RF008",
                (
                    f"Scale mismatch for '{geom_name}'.\n"
                    f"Database : {database_scale}\n"
                    f"Plan     : {plan_scale}"
                )
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["collision_mesh_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info(
        "Collision Meshes Checked...%d",
        stats["collision_mesh_checks"]
    )

    logging.info(
        "Missing....................%d",
        stats["missing_collision_meshes"]
    )

    logging.info(
        "Differences................%d",
        stats["collision_mesh_errors"]
    )

    if stats["collision_mesh_errors"] == 0:

        logging.info("Result.....................PASS")

    else:

        logging.info("Result.....................FAIL")

        logging.info("")

        for detail in audit["details"]:

            if detail["code"] == "RF008":

                logging.info(
                    "%s : %s",
                    detail["code"],
                    detail["message"]
                )
# ============================================================
# RF008 - Collision Geoms
# ============================================================
def audit_rf008_collision_geoms(
        audit,
        database_model,
        model):

    logging.info("")
    logging.info("RF008 - Collision Geoms")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["collision_geom_checks"] = 0
    stats["missing_collision_geoms"] = 0
    stats["collision_geom_errors"] = 0

    # --------------------------------------------------------
    # Compare every primitive collision geom
    # --------------------------------------------------------

    for geom_name, database_geom in \
            database_model["collision_geoms_by_name"].items():

        stats["collision_geom_checks"] += 1

        plan_geom = model["collision_geoms_by_name"].get(
            geom_name
        )

        #
        # Exists ?
        #

        if plan_geom is None:

            stats["missing_collision_geoms"] += 1
            stats["collision_geom_errors"] += 1

            add_detail(
                audit,
                "RF008",
                f"Collision geom '{geom_name}' not found."
            )

            continue

        #
        # Type
        #

        database_type = database_geom.get("type")
        plan_type = plan_geom.get("type")

        #
        # MuJoCo:
        # omitted type -> implicit primitive
        #

        if database_type is None:
            database_type = "implicit"

        if plan_type is None:
            plan_type = "implicit"

        if database_type != plan_type:

            stats["collision_geom_errors"] += 1

            add_detail(
                audit,
                "RF008",
                (
                    f"Type mismatch for '{geom_name}'.\n"
                    f"Database : {database_type}\n"
                    f"Plan     : {plan_type}"
                )
            )

        #
        # Size
        #

        database_size = database_geom.get("size")
        plan_size = plan_geom.get("size")

        if database_size is None:
            database_size = []

        if plan_size is None:
            plan_size = []

        if len(database_size) != len(plan_size):

            stats["collision_geom_errors"] += 1

            add_detail(
                audit,
                "RF008",
                (
                    f"Size vector mismatch for '{geom_name}'."
                )
            )

        elif len(database_size) > 0:

            if not compare_vectors(
                    database_size,
                    plan_size,
                    1e-12):

                stats["collision_geom_errors"] += 1

                add_detail(
                    audit,
                    "RF008",
                    (
                        f"Size mismatch for '{geom_name}'.\n"
                        f"Database : {database_size}\n"
                        f"Plan     : {plan_size}"
                    )
                )

        #
        # Group
        #

        database_group = database_geom.get("group")
        plan_group = plan_geom.get("group")

        if database_group != plan_group:

            stats["collision_geom_errors"] += 1

            add_detail(
                audit,
                "RF008",
                (
                    f"Group mismatch for '{geom_name}'.\n"
                    f"Database : {database_group}\n"
                    f"Plan     : {plan_group}"
                )
            )

        #
        # Contype
        #

        database_contype = database_geom.get("contype")
        plan_contype = plan_geom.get("contype")

        if database_contype != plan_contype:

            stats["collision_geom_errors"] += 1

            add_detail(
                audit,
                "RF008",
                (
                    f"Contype mismatch for '{geom_name}'.\n"
                    f"Database : {database_contype}\n"
                    f"Plan     : {plan_contype}"
                )
            )

        #
        # Conaffinity
        #

        database_conaffinity = database_geom.get(
            "conaffinity"
        )

        plan_conaffinity = plan_geom.get(
            "conaffinity"
        )

        if database_conaffinity != plan_conaffinity:

            stats["collision_geom_errors"] += 1

            add_detail(
                audit,
                "RF008",
                (
                    f"Conaffinity mismatch for '{geom_name}'.\n"
                    f"Database : {database_conaffinity}\n"
                    f"Plan     : {plan_conaffinity}"
                )
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["collision_geom_errors"] > 0:

        audit_fail(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info(
        "Collision Geoms Checked....%d",
        stats["collision_geom_checks"]
    )

    logging.info(
        "Missing....................%d",
        stats["missing_collision_geoms"]
    )

    logging.info(
        "Differences................%d",
        stats["collision_geom_errors"]
    )

    if stats["collision_geom_errors"] == 0:

        logging.info(
            "Result.....................PASS"
        )

    else:

        logging.info(
            "Result.....................FAIL"
        )

        logging.info("")

        for detail in audit["details"]:

            if detail["code"] == "RF008":

                logging.info(
                    "%s : %s",
                    detail["code"],
                    detail["message"]
                )
# ============================================================
# RF008 - Collision Integrity
# ============================================================
def audit_rf008_collision_integrity(
        audit,
        database_model,
        model):

    logging.info("")
    logging.info("============================================================")
    logging.info("RF008 - Collision Integrity")
    logging.info("============================================================")

    # --------------------------------------------------------
    # Collision Meshes
    # --------------------------------------------------------

    audit_rf008_collision_meshes(
        audit,
        database_model,
        model
    )

    # --------------------------------------------------------
    # Collision Geoms
    # --------------------------------------------------------

    audit_rf008_collision_geoms(
        audit,
        database_model,
        model
    )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    stats = audit["statistics"]

    total_checks = (
        stats["collision_mesh_checks"] +
        stats["collision_geom_checks"]
    )

    total_missing = (
        stats["missing_collision_meshes"] +
        stats["missing_collision_geoms"]
    )

    total_errors = (
        stats["collision_mesh_errors"] +
        stats["collision_geom_errors"]
    )

    logging.info("")
    logging.info("Collision Integrity Summary")
    logging.info("----------------------------------------")

    logging.info(
        "Collision Meshes.....%d",
        stats["collision_mesh_checks"]
    )

    logging.info(
        "Collision Geoms......%d",
        stats["collision_geom_checks"]
    )

    logging.info(
        "Total Checked........%d",
        total_checks
    )

    logging.info(
        "Missing..............%d",
        total_missing
    )

    logging.info(
        "Differences..........%d",
        total_errors
    )

    if total_errors == 0:

        logging.info(
            "Result...............PASS"
        )

    else:

        logging.info(
            "Result...............FAIL"
        )

        logging.info("")
        logging.info("Collision Integrity Details")
        logging.info("----------------------------------------")

        for detail in audit["details"]:

            if detail["code"] == "RF008":

                logging.info(detail["message"])
# ============================================================
# Statistics Helpers para RF009
# ============================================================
def increment_check(stats, key):
    """
    Increment local and global check counters.
    """

    stats[key] += 1
    stats["reference_checks"] += 1
def increment_error(stats, key):
    """
    Increment local and global error counters.
    """

    stats[key] += 1
    stats["reference_errors"] += 1
def increment_missing(stats, key):
    """
    Increment missing counter.
    """

    stats[key] += 1
# ============================================================
# RF009 - Body References
# ============================================================
def audit_rf009_body_reference(
        audit,
        database_model,
        model):

    logging.info("")
    logging.info("RF009 - Body References")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["body_reference_checks"] = 0
    stats["body_reference_errors"] = 0
    stats["missing_bodies"] = 0

    # --------------------------------------------------------
    # Compare every body
    # --------------------------------------------------------

    for body_name, database_body in database_model["bodies_by_name"].items():

        increment_check(
            stats,
            "body_reference_checks"
        )

        plan_body = model["bodies_by_name"].get(body_name)

        if plan_body is None:

            increment_missing(
                stats,
                "missing_bodies"
            )

            increment_error(
                stats,
                "body_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                f"Body '{body_name}' not found in Coppelia plan.",
                body=body_name
            )

            continue

        compare_fields(

            audit=audit,
            stats=stats,
            code="RF009",

            object_name=f"Body '{body_name}'",

            database_object=database_body,
            plan_object=plan_body,

            fields=[

                "parent",
                "parent_id"

            ],

            error_counter="body_reference_errors",

            body=body_name

        )

    # --------------------------------------------------------
    # Extra bodies
    # --------------------------------------------------------

    for body_name in model["bodies_by_name"]:

        if body_name not in database_model["bodies_by_name"]:

            increment_error(
                stats,
                "body_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                f"Extra body '{body_name}' exists in Coppelia plan.",
                body=body_name
            )

    # --------------------------------------------------------

    if stats["body_reference_errors"] > 0:

        audit_fail(audit)

    logging.info(
        "Bodies Checked.%d",
        stats["body_reference_checks"]
    )

    logging.info(
        "Missing Bodies.%d",
        stats["missing_bodies"]
    )

    logging.info(
        "Differences.%d",
        stats["body_reference_errors"]
    )

    logging.info(
        "Result.%s",
        rf_status(stats["body_reference_errors"])
    )
# ============================================================
# RF009 - Joint References
# ============================================================
def audit_rf009_joint_reference(
        audit,
        database_model,
        model):

    logging.info("")
    logging.info("RF009 - Joint References")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["joint_reference_checks"] = 0
    stats["joint_reference_errors"] = 0
    stats["missing_joints"] = 0

    # --------------------------------------------------------
    # Compare every joint
    # --------------------------------------------------------

    for joint_name, database_joint in database_model["joints_by_name"].items():

        increment_check(
            stats,
            "joint_reference_checks"
        )

        plan_joint = model["joints_by_name"].get(joint_name)

        #
        # Missing joint
        #

        if plan_joint is None:

            increment_missing(
                stats,
                "missing_joints"
            )

            increment_error(
                stats,
                "joint_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                f"Joint '{joint_name}' not found in Coppelia plan.",
                joint=joint_name
            )

            continue

        # ----------------------------------------------------
        # Compare IDs
        # ----------------------------------------------------

        compare_fields(

            audit=audit,
            stats=stats,
            code="RF009",

            object_name=f"Joint '{joint_name}'",

            database_object=database_joint,
            plan_object=plan_joint,

            fields=[
                "parent_body_id",
                "child_body_id"
            ],

            error_counter="joint_reference_errors",

            joint=joint_name

        )

        # ----------------------------------------------------
        # Resolve parent body name from Robot Database
        # ----------------------------------------------------

        parent_body = database_model["bodies_by_id"].get(
            database_joint.get("parent_body_id")
        )

        database_parent_name = None

        if parent_body is not None:

            database_parent_name = parent_body.get("name")

        if database_parent_name != plan_joint.get("parent_body"):

            increment_error(
                stats,
                "joint_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                (
                    f"Joint '{joint_name}': field 'parent_body' differs.\n"
                    f"Database : {database_parent_name}\n"
                    f"Plan     : {plan_joint.get('parent_body')}"
                ),
                joint=joint_name
            )

        # ----------------------------------------------------
        # Resolve child body name from Robot Database
        # ----------------------------------------------------

        child_body = database_model["bodies_by_id"].get(
            database_joint.get("child_body_id")
        )

        database_child_name = None

        if child_body is not None:

            database_child_name = child_body.get("name")

        if database_child_name != plan_joint.get("child_body"):

            increment_error(
                stats,
                "joint_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                (
                    f"Joint '{joint_name}': field 'child_body' differs.\n"
                    f"Database : {database_child_name}\n"
                    f"Plan     : {plan_joint.get('child_body')}"
                ),
                joint=joint_name
            )

    # --------------------------------------------------------
    # Extra joints
    # --------------------------------------------------------

    for joint_name in model["joints_by_name"]:

        if joint_name not in database_model["joints_by_name"]:

            increment_error(
                stats,
                "joint_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                f"Extra joint '{joint_name}' exists in Coppelia plan.",
                joint=joint_name
            )

    # --------------------------------------------------------

    if stats["joint_reference_errors"] > 0:

        audit_fail(audit)

    logging.info(
        "Joints Checked.....%d",
        stats["joint_reference_checks"]
    )

    logging.info(
        "Missing............%d",
        stats["missing_joints"]
    )

    logging.info(
        "Differences........%d",
        stats["joint_reference_errors"]
    )

    logging.info(
        "Result.............%s",
        rf_status(stats["joint_reference_errors"])
    )
# ============================================================
# RF009 - Site References
# ============================================================
def audit_rf009_site_reference(
        audit,
        database_model,
        model):

    logging.info("")
    logging.info("RF009 - Site References")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["site_reference_checks"] = 0
    stats["site_reference_errors"] = 0
    stats["missing_sites"] = 0

    # --------------------------------------------------------

    for site_name, database_site in database_model["sites_by_name"].items():

        increment_check(stats, "site_reference_checks")

        plan_site = model["sites_by_name"].get(site_name)

        if plan_site is None:

            increment_missing(stats, "missing_sites")
            increment_error(stats, "site_reference_errors")

            add_detail(

                audit,

                "RF009",

                f"Site '{site_name}' not found in Coppelia plan.",

                site=site_name

            )

            continue

        compare_fields(

            audit=audit,
            stats=stats,
            code="RF009",

            object_name=f"Site '{site_name}'",

            database_object=database_site,
            plan_object=plan_site,

            fields=[

                "body"

            ],

            error_counter="site_reference_errors",

            site=site_name

        )

    # --------------------------------------------------------
    # Extra sites
    # --------------------------------------------------------

    for site_name in model["sites_by_name"]:

        if site_name not in database_model["sites_by_name"]:

            increment_error(stats, "site_reference_errors")

            add_detail(

                audit,

                "RF009",

                f"Extra site '{site_name}' exists in Coppelia plan.",

                site=site_name

            )

    # --------------------------------------------------------

    if stats["site_reference_errors"] > 0:

        audit_fail(audit)

    logging.info("Sites Checked......%d", stats["site_reference_checks"])
    logging.info("Missing............%d", stats["missing_sites"])
    logging.info("Differences........%d", stats["site_reference_errors"])
    logging.info("Result.............%s",
                 rf_status(stats["site_reference_errors"]))
# ============================================================
# RF009 - Mesh References
# ============================================================
def audit_rf009_mesh_reference(
        audit,
        database_model,
        model):

    logging.info("")
    logging.info("RF009 - Mesh References")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["mesh_reference_checks"] = 0
    stats["mesh_reference_errors"] = 0

    # --------------------------------------------------------
    # Build lookup tables by geom name
    # --------------------------------------------------------

    plan_visual_by_geom = {}

    for mesh in model["visual_meshes"]:

        geom_name = mesh.get("geom")

        if geom_name:
            plan_visual_by_geom[geom_name] = mesh

    plan_collision_by_geom = {}

    for mesh in model["collision_meshes"]:

        geom_name = mesh.get("geom")

        if geom_name:
            plan_collision_by_geom[geom_name] = mesh

    # --------------------------------------------------------
    # Visual meshes
    # --------------------------------------------------------

    for geom_name in database_model["visual_meshes_by_name"]:

        increment_check(
            stats,
            "mesh_reference_checks"
        )

        if geom_name not in plan_visual_by_geom:

            increment_error(
                stats,
                "mesh_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                f"Visual mesh '{geom_name}' not found in Coppelia plan.",
                mesh=geom_name
            )

    # --------------------------------------------------------
    # Collision meshes
    # --------------------------------------------------------

    for geom_name in database_model["collision_meshes_by_name"]:

        increment_check(
            stats,
            "mesh_reference_checks"
        )

        if geom_name not in plan_collision_by_geom:

            increment_error(
                stats,
                "mesh_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                f"Collision mesh '{geom_name}' not found in Coppelia plan.",
                mesh=geom_name
            )

    # --------------------------------------------------------
    # Extra visual meshes
    # --------------------------------------------------------

    for geom_name in plan_visual_by_geom:

        if geom_name not in database_model["visual_meshes_by_name"]:

            increment_error(
                stats,
                "mesh_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                f"Extra visual mesh '{geom_name}' exists in Coppelia plan.",
                mesh=geom_name
            )

    # --------------------------------------------------------
    # Extra collision meshes
    # --------------------------------------------------------

    for geom_name in plan_collision_by_geom:

        if geom_name not in database_model["collision_meshes_by_name"]:

            increment_error(
                stats,
                "mesh_reference_errors"
            )

            add_detail(
                audit,
                "RF009",
                f"Extra collision mesh '{geom_name}' exists in Coppelia plan.",
                mesh=geom_name
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["mesh_reference_errors"] > 0:
        audit_fail(audit)

    logging.info(
        "Meshes Checked.%d",
        stats["mesh_reference_checks"]
    )

    logging.info(
        "Differences.%d",
        stats["mesh_reference_errors"]
    )

    logging.info(
        "Result.%s",
        rf_status(stats["mesh_reference_errors"])
    )
# ============================================================
# RF009 - Summary
# ============================================================
def audit_rf009_summary(audit):

    stats = audit["statistics"]

    logging.info("")
    logging.info("============================================================")
    logging.info("RF009 - Cross Reference Integrity")
    logging.info("============================================================")

    logging.info(
        "Total Checks.......%d",
        stats["reference_checks"]
    )

    logging.info(
        "Differences........%d",
        stats["reference_errors"]
    )

    logging.info("")

    logging.info(
        "Body References....%s",
        rf_status(
            stats["body_reference_errors"]
        )
    )

    logging.info(
        "Joint References...%s",
        rf_status(
            stats["joint_reference_errors"]
        )
    )

    logging.info(
        "Site References....%s",
        rf_status(
            stats["site_reference_errors"]
        )
    )

    logging.info(
        "Mesh References....%s",
        rf_status(
            stats["mesh_reference_errors"]
        )
    )

    logging.info("")

    logging.info(
        "Overall............%s",
        rf_status(
            stats["reference_errors"]
        )
    )
    ########################################################
    # DEBUG
    ########################################################
    logging.info("")
    logging.info("First audit details")
    logging.info("----------------------------------------")
    for detail in audit["details"][:10]:
        logging.info("%s", detail)


    logging.info("")
    logging.info("First RF009 Mesh Details")
    logging.info("----------------------------------------")
    count = 0
    for detail in audit["details"]:
        if detail["code"] != "RF009":
            continue
        if "Mesh" not in detail["message"]:
            continue
        logging.info("%s", detail)
        count += 1
        if count == 10:
            break
 
    logging.info("")
    logging.info("First RF009 Joint Details")
    logging.info("----------------------------------------")
    count = 0
    for detail in audit["details"]:
        if detail["code"] != "RF009":
            continue
        if "Joint" not in detail["message"]:
            continue
        logging.info("%s", detail)
        count += 1
        if count == 10:
            break

def audit_relative_frames(
        report,
        database_model,
        model,
        config):
    """
    Audit 03

    Verify that all relative frames reconstructed in the
    Coppelia plan match the original robot database.

    Planned checks

        RF001 - Body Position
        RF002 - Body Orientation
        RF003 - Joint Position
        RF004 - Joint Orientation
        RF005 - Site Position
        RF006 - Site Orientation
        RF007 - Visual Mesh Integrity
        RF008 - Collision Geometry Integrity
        RF009 - Relative Frame Consistency
    """

    logging.info("")
    logging.info("============================================================")
    logging.info("Audit 03 : Relative Frames")
    logging.info("============================================================")

    audit = create_audit(
        "Audit 03 - Relative Frames"
    )

    report["audits"]["relative_frames"] = audit

    # --------------------------------------------------------
    # Statistics
    # --------------------------------------------------------

    stats = audit["statistics"]

    #
    # RF001
    #
    stats["body_position_checks"] = 0
    stats["body_position_errors"] = 0
    stats["body_position_checks"] = 0
    stats["missing_bodies"] = 0
    stats["invalid_positions"] = 0
    stats["body_position_errors"] = 0

    #
    # RF002
    #
    stats["body_orientation_checks"] = 0
    stats["body_orientation_errors"] = 0

    #
    # RF003
    #
    stats["joint_position_checks"] = 0
    stats["joint_position_errors"] = 0

    #
    # RF004
    #
    stats["joint_orientation_checks"] = 0
    stats["joint_orientation_errors"] = 0

    #
    # RF005
    #

    stats["site_position_checks"] = 0
    stats["site_position_errors"] = 0

    #
    # RF006
    #
    stats["site_orientation_checks"] = 0
    stats["site_orientation_errors"] = 0

    #
    # RF007
    #
    stats["visual_mesh_checks"] = 0
    stats["visual_mesh_errors"] = 0

    #
    # RF008
    #
    stats["collision_checks"] = 0
    stats["collision_errors"] = 0

    #
    # RF009
    #
    stats["consistency_checks"] = 0
    stats["consistency_errors"] = 0
    stats["body_reference_checks"] = 0
    stats["body_reference_errors"] = 0
    stats["joint_reference_checks"] = 0
    stats["joint_reference_errors"] = 0
    stats["site_reference_checks"] = 0
    stats["site_reference_errors"] = 0
    stats["mesh_reference_checks"] = 0
    stats["mesh_reference_errors"] = 0
    stats["reference_checks"] = 0
    stats["reference_errors"] = 0


    # --------------------------------------------------------
    # RF001
    # --------------------------------------------------------
    audit_rf001_body_position(
        audit,
        database_model,
        model,
        config["audit"]["position_tolerance"]
    )

    # --------------------------------------------------------
    # RF002
    # --------------------------------------------------------
    audit_rf002_body_orientation(
        audit,
        database_model,
        model,
        config["audit"]["rotation_tolerance"]
    )

    # --------------------------------------------------------
    # RF003
    # --------------------------------------------------------
    audit_rf003_joint_position(
        audit,
        database_model,
        model,
        config["audit"]["position_tolerance"]
    )
    # --------------------------------------------------------
    # RF004
    # --------------------------------------------------------
    audit_rf004_joint_orientation(
        audit,
        database_model,
        model,
        config["audit"]["rotation_tolerance"]
    )
    # --------------------------------------------------------
    # RF005
    # --------------------------------------------------------
    audit_rf005_site_position(
        audit,
        database_model,
        model,
        config["audit"]["position_tolerance"]
    )
    # --------------------------------------------------------
    # RF006
    # --------------------------------------------------------
    audit_rf006_site_orientation(
        audit,
        database_model,
        model,
        config["audit"]["rotation_tolerance"]
    )
    # --------------------------------------------------------
    # RF007
    # --------------------------------------------------------
    audit_rf007_visual_mesh_integrity(
        audit,
        database_model,
        model)
    # --------------------------------------------------------
    # RF008
    # --------------------------------------------------------
    audit_rf008_collision_integrity(
        audit,
        database_model,
        model
    )
    # --------------------------------------------------------
    # RF009
    # --------------------------------------------------------
    audit_rf009_body_reference(audit,database_model,model)
    audit_rf009_joint_reference(audit,database_model,model)
    audit_rf009_site_reference(audit,database_model,model)
    audit_rf009_mesh_reference(audit,database_model,model)
    audit_rf009_summary(audit)

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------
    if audit["status"] == "NOT_EXECUTED":
        audit_pass(audit)

    # --------------------------------------------------------
    # Log
    # --------------------------------------------------------

    logging.info("")
    logging.info("Relative Frame Audits")
    logging.info("----------------------------------------")

    logging.info("RF001 - Body Position.............%s",rf_status(stats["body_position_errors"]))
    logging.info("RF002 - Body Orientation..........%s",rf_status(stats["body_orientation_errors"]))
    logging.info("RF003 - Joint Position............%s",rf_status(stats["joint_position_errors"]))
    logging.info("RF004 - Joint Orientation.........%s",rf_status(stats["joint_orientation_errors"]))
    logging.info("RF005 - Site Position.............%s",rf_status(stats["site_position_errors"]))
    logging.info("RF006 - Site Orientation..........%s",rf_status(stats["site_orientation_errors"]))
    logging.info("RF007 - Visual Mesh Integrity.....%s",rf_status(stats["visual_mesh_errors"]))
    logging.info("RF008 - Collision Integrity......%s", rf_status(stats["collision_mesh_errors"] +
        stats["collision_geom_errors"]))
    logging.info("RF009 - Relative Consistency......%s",rf_status(stats["reference_errors"]))

    logging.info("")
    logging.info("Audit Result........NOT EXECUTED")

# ============================================================
# Audit 04 - World Frames
# ============================================================
# ============================================================
# Build Dynamics Index
# ============================================================
def build_dynamics_index(database):

    logging.info("")
    logging.info("============================================================")
    logging.info("Building Dynamics Index")
    logging.info("============================================================")

    model = {

        # ----------------------------------------------------
        # Collections
        # ----------------------------------------------------

        "joint_dynamics": [],

        # ----------------------------------------------------
        # Lookup tables
        # ----------------------------------------------------

        "joint_dynamics_by_name": {},

        # ----------------------------------------------------
        # Statistics
        # ----------------------------------------------------

        "statistics": {

            "joint_dynamics": 0

        }

    }

    # ========================================================
    # Read sections
    # ========================================================

    pd_controller = database.get(
        "pd_controller",
        {}
    )

    stiffness = pd_controller.get(
        "stiffness",
        {}
    )

    damping = pd_controller.get(
        "damping",
        {}
    )

    default_pose = database.get(
        "default_pose",
        {}
    )

    joint_angles = default_pose.get(
        "joint_angles",
        {}
    )

    # ========================================================
    # DEBUG
    # ========================================================

    logging.info("")
    logging.info("Dynamics JSON keys")
    logging.info("----------------------------------------")

    logging.info(
        "PD Groups.............%d",
        len(stiffness)
    )

    logging.info(
        "Joint Angles..........%d",
        len(joint_angles)
    )

    # ========================================================
    # Build Joint Dynamics
    # ========================================================

    for joint_name, default_position in joint_angles.items():
            
            #
            # Determine group
            #

            group = joint_group(joint_name)

            kp = stiffness.get(group)
            kd = damping.get(group)

            configured = (
                group is not None
                and kp is not None
                and kd is not None
            )

            entry = {

                "name": joint_name,

                "configured": configured,

                "group": group,

                "kp": kp,

                "kd": kd,

                "default_position": default_position

            }

            model["joint_dynamics"].append(entry)

            model["joint_dynamics_by_name"][joint_name] = entry

    # ========================================================
    # Statistics
    # ========================================================

    stats = model["statistics"]

    stats["joint_dynamics"] = len(
        model["joint_dynamics"]
    )

    # ========================================================
    # Log
    # ========================================================

    logging.info("")
    logging.info("Dynamics Summary")
    logging.info("----------------------------------------")

    logging.info(
        "Configured Joints.....%d",
        stats["joint_dynamics"]
    )

    logging.info("")

    if model["joint_dynamics"]:

        logging.info(
            "First Joint..........%r",
            model["joint_dynamics"][0]
        )

    logging.info("")

    logging.info(
        "Dynamics Index.......%d",
        len(
            model["joint_dynamics_by_name"]
        )
    )

    logging.info("")

    logging.info(
        "Dynamics Index built successfully."
    )

    return model
# ============================================================
# DY001 - Joint Dynamics
# ============================================================
def audit_dy001_joint_dynamics(
    database_model,
    dynamics_model
):

    audit = {

        "checked": 0,
        "configured": 0,
        "missing": 0,
        "missing_group": 0,
        "missing_default_position": 0,
        "missing_kp": 0,
        "missing_kd": 0,
        "details": [],
        "result": "PASS"

    }


    # ===================================================
    # DEBUG
    # ===================================================
    logging.info("")
    logging.info(
        "Dynamics Index Size...%d",
        len(dynamics_model["joint_dynamics_by_name"])
    )

    logging.info("")
    logging.info("DY001 - Joint Dynamics")
    logging.info("----------------------------------------")

    # ========================================================
    # Check every joint in robot database
    # ========================================================

    for joint in database_model["joints"]:

        audit["checked"] += 1

        joint_name = joint["name"]

        dynamics = dynamics_model["joint_dynamics_by_name"].get(
            joint_name
        )

        #
        # Joint not found
        #
        if dynamics is None:
            #
            # Joint not present in RL configuration.
            #
            continue

        #
        # Configured
        #
        if not dynamics["configured"]:

            #
            # Present but intentionally not controlled.
            #

            continue

        audit["configured"] += 1

        #
        # Group
        #
        if dynamics.get("group") is None:
            audit["missing_group"] += 1
            audit["result"] = "FAIL"
            add_detail(
                audit,
                "DY001",
                f"Joint '{joint_name}' has no group.",
                joint=joint_name
            )

        #
        # Default Position
        #
        if dynamics.get("default_position") is None:
            audit["missing_default_position"] += 1
            audit["result"] = "FAIL"
            add_detail(
                audit,
                "DY001",
                f"Joint '{joint_name}' has no default position.",
                joint=joint_name
            )

        #
        # KP
        #
        if dynamics.get("kp") is None:
            audit["missing_kp"] += 1
            audit["result"] = "FAIL"
            add_detail(
                audit,
                "DY001",
                f"Joint '{joint_name}' has no KP.",
                joint=joint_name
            )

        #
        # KD
        #
        if dynamics.get("kd") is None:
            audit["missing_kd"] += 1
            audit["result"] = "FAIL"
            add_detail(
                audit,
                "DY001",
                f"Joint '{joint_name}' has no KD.",
                joint=joint_name



            )

    # ========================================================
    # Log
    # ========================================================

    logging.info(
        "Joints Checked..........%d",
        audit["checked"]
    )

    logging.info(
        "Configured..............%d",
        audit["configured"]
    )

    logging.info(
        "Missing.................%d",
        audit["missing"]
    )

    logging.info(
        "Missing Group...........%d",
        audit["missing_group"]
    )

    logging.info(
        "Missing KP..............%d",
        audit["missing_kp"]
    )

    logging.info(
        "Missing KD..............%d",
        audit["missing_kd"]
    )

    logging.info(
        "Missing Default Pose....%d",
        audit["missing_default_position"]
    )

    logging.info(
        "Result..................%s",
        audit["result"]
    )

    return audit
# ============================================================
# DY002 - Joint Limits
# ============================================================
def audit_dy002_joint_limits(
    database_model,
    dynamics_model
):

    audit = {

        "checked": 0,
        "configured": 0,
        "missing_limits": 0,
        "outside_limits": 0,
        "details": [],
        "result": "PASS"

    }

    logging.info("")
    logging.info("DY002 - Joint Limits")
    logging.info("----------------------------------------")

    # ========================================================
    # Check configured joints
    # ========================================================

    for joint_name, dynamics in \
            dynamics_model["joint_dynamics_by_name"].items():

        audit["checked"] += 1

        if dynamics.get("configured"):

            audit["configured"] += 1

        database_joint = \
            database_model["joints_by_name"].get(
                joint_name
            )

        if database_joint is None:

            continue

        #
        # Joint limits
        #

        limits = database_joint.get("range")

        if limits is None or len(limits) != 2:

            audit["missing_limits"] += 1
            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY002",

                f"Joint '{joint_name}' has no limits.",

                joint=joint_name

            )

            continue

        minimum = limits[0]
        maximum = limits[1]

        #
        # Default Position
        #

        position = dynamics.get("default_position")

        #
        # Joints without default pose
        #
        # They are ignored because they are
        # not controlled by RL.
        #

        if position is None:

            continue

        #
        # Range Check
        #

        if position < minimum or position > maximum:

            audit["outside_limits"] += 1
            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY002",

                (
                    f"Joint '{joint_name}' default position "
                    f"{position} outside limits "
                    f"[{minimum}, {maximum}]."
                ),

                joint=joint_name

            )

    # ========================================================
    # Log
    # ========================================================

    logging.info(
        "Joints Checked..........%d",
        audit["checked"]
    )

    logging.info(
        "Configured..............%d",
        audit["configured"]
    )

    logging.info(
        "Missing Limits..........%d",
        audit["missing_limits"]
    )

    logging.info(
        "Outside Limits..........%d",
        audit["outside_limits"]
    )

    logging.info(
        "Result..................%s",
        audit["result"]
    )

    return audit
# ============================================================
# DY003 - PD Controller Parameters
# ============================================================
def audit_dy003_pd_parameters(
    database_model,
    dynamics_model
):

    VALID_GROUPS = {

        "hip_pitch",
        "hip_roll",
        "hip_yaw",

        "knee",
        "ankle",

        "waist",

        "shoulder_pitch",
        "shoulder_roll",
        "shoulder_yaw",

        "elbow",

        "wrist_roll",
        "wrist_pitch",
        "wrist_yaw",

        "hand",

        "neck"

    }

    audit = {

        "checked": 0,

        "configured": 0,

        "missing_group": 0,
        "invalid_group": 0,

        "missing_kp": 0,
        "invalid_kp": 0,

        "missing_kd": 0,
        "invalid_kd": 0,

        "details": [],

        "result": "PASS"

    }

    logging.info("")
    logging.info("DY003 - PD Controller Parameters")
    logging.info("----------------------------------------")

    # ========================================================
    # Check configured joints only
    # ========================================================

    for joint_name, dynamics in \
            dynamics_model["joint_dynamics_by_name"].items():

        audit["checked"] += 1

        #
        # Ignore joints that are not controlled by RL
        #

        if not dynamics.get("configured", False):

            continue

        audit["configured"] += 1

        # ----------------------------------------------------
        # Group
        # ----------------------------------------------------

        group = dynamics.get("group")

        if group is None:

            audit["missing_group"] += 1
            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY003A",

                f"Joint '{joint_name}' has no group.",

                joint=joint_name

            )

            continue

        if group not in VALID_GROUPS:

            audit["invalid_group"] += 1
            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY003B",

                f"Joint '{joint_name}' uses invalid group '{group}'.",

                joint=joint_name

            )

        # ----------------------------------------------------
        # KP
        # ----------------------------------------------------

        kp = dynamics.get("kp")

        if kp is None:

            audit["missing_kp"] += 1
            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY003C",

                f"Joint '{joint_name}' has no KP.",

                joint=joint_name

            )

        elif kp <= 0:

            audit["invalid_kp"] += 1
            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY003D",

                f"Joint '{joint_name}' has invalid KP ({kp}).",

                joint=joint_name

            )

        # ----------------------------------------------------
        # KD
        # ----------------------------------------------------

        kd = dynamics.get("kd")

        if kd is None:

            audit["missing_kd"] += 1
            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY003E",

                f"Joint '{joint_name}' has no KD.",

                joint=joint_name

            )

        elif kd <= 0:

            audit["invalid_kd"] += 1
            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY003F",

                f"Joint '{joint_name}' has invalid KD ({kd}).",

                joint=joint_name

            )

    # ========================================================
    # Log
    # ========================================================

    logging.info(
        "Joints Checked..........%d",
        audit["checked"]
    )

    logging.info(
        "Configured..............%d",
        audit["configured"]
    )

    logging.info(
        "Missing Group...........%d",
        audit["missing_group"]
    )

    logging.info(
        "Invalid Group...........%d",
        audit["invalid_group"]
    )

    logging.info(
        "Missing KP..............%d",
        audit["missing_kp"]
    )

    logging.info(
        "Invalid KP..............%d",
        audit["invalid_kp"]
    )

    logging.info(
        "Missing KD..............%d",
        audit["missing_kd"]
    )

    logging.info(
        "Invalid KD..............%d",
        audit["invalid_kd"]
    )

    logging.info(
        "Result..................%s",
        audit["result"]
    )

    return audit
# ============================================================
# DY004 - Controller Coverage
# ============================================================
def audit_dy004_controller_coverage(
    database_model,
    dynamics_model
):

    audit = {

        "robot_joints": 0,
        "configured": 0,
        "not_configured": 0,
        "coverage": 0.0,

        "details": [],

        "result": "PASS"

    }

    logging.info("")
    logging.info("DY004 - Controller Coverage")
    logging.info("----------------------------------------")

    # ========================================================
    # Check every robot joint
    # ========================================================

    for joint in database_model["joints"]:

        audit["robot_joints"] += 1

        joint_name = joint["name"]

        dynamics = dynamics_model["joint_dynamics_by_name"].get(
            joint_name
        )

        #
        # No dynamics entry
        #

        if dynamics is None:

            audit["not_configured"] += 1

            add_detail(

                audit,

                "DY004A",

                f"Joint '{joint_name}' has no controller configuration.",

                joint=joint_name

            )

            continue

        #
        # Configured
        #

        if dynamics.get("configured", False):

            audit["configured"] += 1

        else:

            audit["not_configured"] += 1

            add_detail(

                audit,

                "DY004B",

                f"Joint '{joint_name}' is not controlled by RL.",

                joint=joint_name

            )

    # ========================================================
    # Coverage
    # ========================================================

    if audit["robot_joints"] > 0:

        audit["coverage"] = (

            100.0

            * audit["configured"]

            / audit["robot_joints"]

        )

    # ========================================================
    # Log
    # ========================================================

    logging.info(
        "Robot Joints............%d",
        audit["robot_joints"]
    )

    logging.info(
        "Configured..............%d",
        audit["configured"]
    )

    logging.info(
        "Not Configured..........%d",
        audit["not_configured"]
    )

    logging.info(
        "Coverage................%.2f %%",
        audit["coverage"]
    )

    logging.info(
        "Result..................%s",
        audit["result"]
    )

    return audit
# ============================================================
# DY005 - Pipeline Structural Consistency
# ============================================================
def audit_dy005_pipeline_consistency(
    database_model,
    model,
    dynamics_model
):

    logging.info("")
    logging.info("DY005 - Pipeline Structural Consistency")
    logging.info("----------------------------------------")

    audit = {

        "checked": 0,

        "missing_database_joint": 0,
        "missing_plan_joint": 0,

        "joint_id_errors": 0,

        "parent_errors": 0,
        "child_errors": 0,

        "parent_id_errors": 0,
        "child_id_errors": 0,

        "type_errors": 0,

        "axis_errors": 0,

        "range_errors": 0,

        "details": [],

        "result": "PASS"

    }

    #
    # statistics object
    #

    stats = audit

    # ========================================================
    # Compare every controller joint
    # ========================================================

    for joint_name, dynamics_joint in \
            dynamics_model["joint_dynamics_by_name"].items():

        #
        # Ignore joints not configured
        #

        if not dynamics_joint.get("configured", False):

            continue

        stats["checked"] += 1

        # ----------------------------------------------------
        # Robot Database
        # ----------------------------------------------------

        database_joint = \
            database_model["joints_by_name"].get(
                joint_name
            )

        if database_joint is None:

            stats["missing_database_joint"] += 1

            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY005A",

                (
                    f"Joint '{joint_name}' "
                    f"not found in Robot Database."
                ),

                joint=joint_name

            )

            continue

        # ----------------------------------------------------
        # Coppelia Plan
        # ----------------------------------------------------

        plan_joint = \
            model["joints_by_name"].get(
                joint_name
            )

        if plan_joint is None:

            stats["missing_plan_joint"] += 1

            audit["result"] = "FAIL"

            add_detail(

                audit,

                "DY005B",

                (
                    f"Joint '{joint_name}' "
                    f"not found in Coppelia Plan."
                ),

                joint=joint_name

            )

            continue

        # ----------------------------------------------------
        # Structural comparison
        # ----------------------------------------------------

        compare_joint(

            audit,
            stats,

            joint_name,

            database_joint,

            plan_joint

        )

    # ========================================================
    # Log Summary
    # ========================================================

    logging.info("")
    logging.info("DY005 - Structural Consistency")
    logging.info("----------------------------------------")

    logging.info(
        "Result...................%s",
        audit["result"]
    )

    log_audit_details(audit)

    return audit


# ============================================================
# Joint Group
# ============================================================
def joint_group(joint_name):

    if "hip_yaw" in joint_name:
        return "hip_yaw"

    if "hip_roll" in joint_name:
        return "hip_roll"

    if "hip_pitch" in joint_name:
        return "hip_pitch"

    if "knee" in joint_name:
        return "knee"

    if "ankle" in joint_name:
        return "ankle"

    if "waist" in joint_name or "torso" in joint_name:
        return "waist"

    if "shoulder_pitch" in joint_name:
        return "shoulder_pitch"

    if "shoulder_roll" in joint_name:
        return "shoulder_roll"

    if "shoulder_yaw" in joint_name:
        return "shoulder_yaw"

    if "elbow" in joint_name:
        return "elbow"

    if "wrist_roll" in joint_name:
        return "wrist_roll"

    if "wrist_pitch" in joint_name:
        return "wrist_pitch"

    if "wrist_yaw" in joint_name:
        return "wrist_yaw"

    if "thumb" in joint_name:
        return "hand"

    if "index" in joint_name:
        return "hand"

    if "middle" in joint_name:
        return "hand"

    if "ring" in joint_name:
        return "hand"

    if "little" in joint_name:
        return "hand"

    if "neck" in joint_name:
        return "neck"

    return None
# ============================================================
# Audit Dynamics
# ============================================================
def audit_dynamics(
    report,
    database_model,
    model,
    dynamics_model
):

    logging.info("")
    logging.info("============================================================")
    logging.info("Audit 04 - Dynamics")
    logging.info("============================================================")

    #
    # Create Audit
    #

    report["audits"]["dynamics"] = create_audit(
        "Audit 04 - Dynamics"
    )

    audit = report["audits"]["dynamics"]

    # ==========================================
    # DY001
    # ==========================================

    audit["dy001"] = audit_dy001_joint_dynamics(
        database_model,
        dynamics_model
    )

    # ==========================================
    # DY002
    # ==========================================

    audit["dy002"] = audit_dy002_joint_limits(
        database_model,
        dynamics_model
    )

    # ==========================================
    # DY003
    # ==========================================
    audit["dy003"] = audit_dy003_pd_parameters(
        database_model,
        dynamics_model
    )

    # ==========================================
    # DY004
    # ==========================================
    audit["dy004"] = audit_dy004_controller_coverage(
        database_model,
        dynamics_model
    )
    # ==========================================
    # DY005
    # ==========================================
    audit["dy005"] = \
        audit_dy005_pipeline_consistency(
            database_model,
            model,
            dynamics_model
        )

    #
    # Overall Result
    #

    if (
        audit["dy001"]["result"] == "PASS"
        and audit["dy002"]["result"] == "PASS"
        and audit["dy003"]["result"] == "PASS"
        and audit["dy004"]["result"] == "PASS"
    ):
        audit_pass(audit)
    else:
        audit_fail(audit)

    #
    # Log
    #

    logging.info("")
    logging.info("Dynamics Audits")
    logging.info("----------------------------------------")

    logging.info(
        "DY001 - Joint Dynamics........%s",
        audit["dy001"]["result"]
    )

    logging.info(
        "DY002 - Joint Limits..........%s",
        audit["dy002"]["result"]
    )

    logging.info(
        "DY003 - PD Parameters.........%s",
        audit["dy003"]["result"]
    )

    logging.info(
        "DY004 - Controller Coverage...%s",
        audit["dy004"]["result"]
    )
    logging.info(
        "DY005 - Robot/Controller.......%s",
        audit["dy005"]["result"]
    )

    logging.info("")

    logging.info(
        "Overall.......................%s",
        audit["status"]
    )
# ============================================================
# Audit 05 – Joint Frames
# ============================================================

# ============================================================
# Audit 06 - Joint Axes
# ============================================================

# ============================================================
# Audit 07 – Final Consistency
# ============================================================

# ============================================================
# Logging report
# ============================================================
def log_summary(report):
    """
    Write validation summary to log.
    """

    logging.info("")
    logging.info("============================================================")
    logging.info("GIAR - G1 Kinematic Validation")
    logging.info("============================================================")
    logging.info("")

    # --------------------------------------------------------
    # Program
    # --------------------------------------------------------

    logging.info("Program : %s", report["program"]["name"])
    logging.info("Version : %s", report["program"]["version"])
    logging.info("Robot   : %s", report["robot"]["name"])

    logging.info("")

    # --------------------------------------------------------
    # Input files
    # --------------------------------------------------------

    logging.info("Input files")
    logging.info("----------------------------------------")
    logging.info("Robot Database : %s", report["files"]["robot_database"])
    logging.info("Coppelia Plan  : %s", report["files"]["coppelia_plan"])

    logging.info("")

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    s = report["summary"]

    logging.info("Summary")
    logging.info("----------------------------------------")
    logging.info("Bodies............%d", s["total_bodies"])
    logging.info("Joints............%d", s["total_joints"])
    logging.info("Sites.............%d", s["total_sites"])
    logging.info("Actuators.........%d", s["total_actuators"])
    logging.info("Sensors...........%d", s["total_sensors"])

    logging.info("")

    # --------------------------------------------------------
    # Audits
    # --------------------------------------------------------

    logging.info("Audit Summary")
    logging.info("----------------------------------------")

    if report["audits"]:

        for audit in report["audits"].values():

            dots = "." * max(1, 30 - len(audit["name"]))

            logging.info(
                "%s%s%s",
                audit["name"],
                dots,
                audit["status"].replace("_", " ")
            )

    else:

        logging.info("No audits executed.")

    logging.info("")

    # --------------------------------------------------------
    # Overall status
    # --------------------------------------------------------

    logging.info(
        "Validation completed : %s",
        report["status"]["validation_completed"]
    )

    logging.info("")

    # --------------------------------------------------------
    # Warnings
    # --------------------------------------------------------

    if report["warnings"]:

        logging.info("Warnings")
        logging.info("----------------------------------------")

        for warning in report["warnings"]:

            logging.warning("%s", warning)

        logging.info("")

    # --------------------------------------------------------
    # Errors
    # --------------------------------------------------------

    if report["errors"]:

        logging.info("Errors")
        logging.info("----------------------------------------")

        for error in report["errors"]:

            logging.error("%s", error)

        logging.info("")

    logging.info("Version %s finished.", PROGRAM_VERSION)
# ============================================================
# Log Audit Details
# ============================================================
def log_audit_details(audit):
    """
    Print a standardized report for any audit.

    Sections
    --------
        1) Error Summary
        2) Error Details
    """

    # ========================================================
    # Error Summary
    # ========================================================

    error_items = []

    for key, value in audit.items():

        if not isinstance(value, int):
            continue

        if value <= 0:
            continue

        if (
            key.endswith("_errors")
            or key.startswith("missing_")
        ):

            error_items.append((key, value))

    if error_items:

        logging.info("")
        logging.info("Error Summary")
        logging.info("----------------------------------------")

        for key, value in error_items:

            label = (
                key
                .replace("_", " ")
                .title()
            )

            logging.info(
                "%-28s %4d",
                label,
                value
            )

    # ========================================================
    # Error Details
    # ========================================================

    details = audit.get("details", [])

    if not details:
        return

    logging.info("")
    logging.info("Error Details")
    logging.info("----------------------------------------")

    for detail in details:

        logging.info("")

        logging.info(
            "[%s]",
            detail.get("code", "UNKNOWN")
        )

        if detail.get("joint"):

            logging.info(
                "Joint....................%s",
                detail["joint"]
            )

        if detail.get("field"):

            logging.info(
                "Field....................%s",
                detail["field"]
            )

        #
        # Database value
        #

        if "database_value" in detail:

            logging.info(
                "Database.................%s",
                detail["database_value"]
            )

        #
        # Plan value
        #

        if "plan_value" in detail:

            logging.info(
                "Plan.....................%s",
                detail["plan_value"]
            )

        #
        # Dynamics value
        #

        if "dynamics_value" in detail:

            logging.info(
                "Dynamics.................%s",
                detail["dynamics_value"]
            )

        #
        # Message
        #

        if detail.get("message"):

            logging.info(
                "Message..................%s",
                detail["message"]
            )

# ============================================================
# Main
# ============================================================
def main():

    # ========================================================
    #  Audit 01 → Plan Integrity
    #  Audit 02 → Kinematic Tree
    #  Audit 03 → Relative Frames
    #  Audit 04 → Dynamics
    #  Audit 05 → Assets
    #  Audit 06 → Final Consistency
    # ========================================================

    try:

        # ----------------------------------------------------
        # Load configuration
        # ----------------------------------------------------

        config = load_config()

        robot_name = config["robot_definition"]["robot"]

        output_root = Path(config["paths"]["output_root"])

        robot_output = output_root / robot_name

        robot_output.mkdir(
            parents=True,
            exist_ok=True
        )

        database_file = (
            robot_output /
            config["step1"]["output_database"]
        )

        plan_file = (
            robot_output /
            config["step3"]["coppelia_plan_file"]
        )

        dynamics_file = (
            robot_output /
            config["step11"]["output_database"]
        )

        report_file = (
            robot_output /
            config["step31"]["report_file"]
        )

        log_file = (
            robot_output /
            config["step31"]["log_file"]
        )

        # ----------------------------------------------------
        # Configure logging
        # ----------------------------------------------------

        setup_logging(
            log_file,
            config["config_environment"]["log_level"]
        )

        logging.info("============================================================")
        logging.info(PROGRAM_NAME)
        logging.info("Version %s", PROGRAM_VERSION)
        logging.info("============================================================")

        # ----------------------------------------------------
        # Check files
        # ----------------------------------------------------

        if not database_file.exists():

            raise FileNotFoundError(
                f"Robot database not found:\n{database_file}"
            )

        if not plan_file.exists():

            raise FileNotFoundError(
                f"Coppelia plan not found:\n{plan_file}"
            )

        if not dynamics_file.exists():

            raise FileNotFoundError(
                f"Robot dynamics not found:\n{dynamics_file}"
            )

        # ----------------------------------------------------
        # Load input files
        # ----------------------------------------------------
        logging.info("Loading robot database...")
        database = load_json(database_file)
        database_model = build_database_index(database)

        logging.info("Loading Coppelia plan...")
        plan = load_json(plan_file)
        model = build_model_index(plan)

        logging.info("Loading robot dynamics...")
        dynamics = load_json(dynamics_file)
        dynamics_model = build_dynamics_index(dynamics)

        # ========================================================
        # DEBUG - First Joint
        # ========================================================

        logging.info("")
        logging.info("============================================================")
        logging.info("FIRST DATABASE JOINT")
        logging.info("============================================================")

        logging.info(
            "%r",
            next(
                iter(
                    database_model["joints_by_name"].items()
                ),
                None
            )
        )

        logging.info("")
        logging.info("============================================================")
        logging.info("FIRST COPPELIA JOINT")
        logging.info("============================================================")

        logging.info(
            "%r",
            next(
                iter(
                    model["joints_by_name"].items()
                ),
                None
            )
        )




        # ----------------------------------------------------
        # Create report
        # ----------------------------------------------------

        report = build_empty_report(
            robot_name,
            database_file,
            plan_file,
            database
        )

        # ----------------------------------------------------
        # Audit 01 - Plan Integrity
        # ----------------------------------------------------
        audit_plan_integrity(
            report,
            model
        )

        # ----------------------------------------------------
        # Audit 02 - Kinematic Tree
        # ----------------------------------------------------

        audit_kinematic_tree(
            report,
            model
        )

        # ----------------------------------------------------
        # Audit 03 - Relative Frames
        # ----------------------------------------------------
        audit_relative_frames(
            report,
            database_model,
            model,
            config
        )

        # ----------------------------------------------------
        # Audit 04 - Relative Frames
        # ----------------------------------------------------
        audit_dynamics(
            report,
            database_model,
            model,
            dynamics_model
        )

        # ----------------------------------------------------
        # Validation completed
        # ----------------------------------------------------
        report["status"]["validation_completed"] = True

        # ----------------------------------------------------
        # Save report
        # ----------------------------------------------------
        save_json(
            report_file,
            report
        )

        # ----------------------------------------------------
        # Write log
        # ----------------------------------------------------
        log_summary(report)

        logging.info("")
        logging.info("Report written to:")
        logging.info(report_file)

        logging.info("")
        logging.info("Finished successfully.")

    except Exception:

        logging.exception("Fatal error")

        raise

# ============================================================

if __name__ == "__main__":

    main()