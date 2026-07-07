#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
GIAR - G1 Importer
Program : 3-1_Coppelia_Kinematics_Check.py
Version : 0.3

Purpose
-------
Prepare the infrastructure for kinematic validation.

Version 0.3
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
PROGRAM_VERSION = "0.3"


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

        # ----------------------------------------------------
        # Fast lookup tables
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

        #
        # Hierarchy
        #

        parent = body.get("parent")

        model["parent_by_body"][body_name] = parent

        model["children_by_body"][body_name] = body.get(
            "children",
            []
        )

        if parent is None:

            model["root_bodies"].append(body)

        #
        # Visual meshes
        #

        visual_meshes = body.get("visual_meshes", [])

        for visual_mesh in visual_meshes:

            mesh_name = visual_mesh.get("name", "")

            model["visual_meshes"].append(visual_mesh)

            if mesh_name:

                model["visual_meshes_by_name"][mesh_name] = visual_mesh

        #
        # Collision meshes
        #

        collision_meshes = body.get("collision_meshes", [])

        for collision_mesh in collision_meshes:

            mesh_name = collision_mesh.get("name", "")

            model["collision_meshes"].append(collision_mesh)

            if mesh_name:

                model["collision_meshes_by_name"][mesh_name] = collision_mesh

        #
        # Collision geoms
        #

        collision_geoms = body.get("collision_geoms", [])

        for collision_geom in collision_geoms:

            geom_name = collision_geom.get("name", "")

            model["collision_geoms"].append(collision_geom)

            if geom_name:

                model["collision_geoms_by_name"][geom_name] = collision_geom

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

    # Verifacations
    logging.info("")
    logging.info("DEBUG DATABASE INDEX")
    logging.info(
        "Visual Meshes........%d",
        len(model["visual_meshes"])
    )
    logging.info(
        "Visual Meshes Index..%d",
        len(model["visual_meshes_by_name"])
    )
    logging.info(
        "Collision Meshes.....%d",
        len(model["collision_meshes"])
    )
    logging.info(
        "Collision Geoms......%d",
        len(model["collision_geoms"])
    )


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
        body=None,
        joint=None,
        site=None,
        visual_mesh=None,
        collision_mesh=None,
        collision_geom=None):

    detail = {

        "code": code,

        "message": message

    }

    if body is not None:
        detail["body"] = body

    if joint is not None:
        detail["joint"] = joint

    if site is not None:
        detail["site"] = site

    if visual_mesh is not None:
        detail["visual_mesh"] = visual_mesh

    if collision_mesh is not None:
        detail["collision_mesh"] = collision_mesh

    if collision_geom is not None:
        detail["collision_geom"] = collision_geom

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
            mesh_name = visual_mesh.get("name", "")
            model["visual_meshes"].append(visual_mesh)
            if mesh_name:
                model["visual_meshes_by_name"][mesh_name] = visual_mesh
        model["statistics"]["visual_meshes"] += len(visual_meshes)

        #
        # Collision meshes
        #
        collision_meshes = body.get("collision_meshes", [])
        for collision_mesh in collision_meshes:
            mesh_name = collision_mesh.get("name", "")
            model["collision_meshes"].append(collision_mesh)
            if mesh_name:
                model["collision_meshes_by_name"][mesh_name] = collision_mesh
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
# RF007 - Visual Mesh Position
# ============================================================
def audit_rf007_visual_mesh_position(
        audit,
        database_model,
        model,
        tolerance):

    logging.info("")
    logging.info("RF007 - Visual Mesh Position")
    logging.info("----------------------------------------")

    stats = audit["statistics"]

    stats["visual_mesh_checks"] = 0
    stats["missing_visual_meshes"] = 0
    stats["visual_mesh_position_errors"] = 0

    # --------------------------------------------------------
    # Compare every visual mesh
    # --------------------------------------------------------

    for mesh_name, database_mesh in database_model["visual_meshes_by_name"].items():

        stats["visual_mesh_checks"] += 1

        #
        # Mesh exists ?
        #

        plan_mesh = model["visual_meshes_by_name"].get(mesh_name)

        if plan_mesh is None:

            stats["missing_visual_meshes"] += 1
            stats["visual_mesh_position_errors"] += 1

            add_detail(
                audit,
                "RF007",
                f"Visual mesh '{mesh_name}' not found.",
                visual_mesh=mesh_name
            )

            continue

        #
        # Parent body
        #

        database_body = database_mesh.get("body")
        plan_body = plan_mesh.get("body")

        if database_body != plan_body:

            stats["visual_mesh_position_errors"] += 1

            add_detail(
                audit,
                "RF007",
                (
                    f"Visual mesh '{mesh_name}' belongs to "
                    f"'{plan_body}' instead of '{database_body}'."
                ),
                visual_mesh=mesh_name
            )

            continue

        #
        # Position
        #

        database_position = database_mesh.get("pos")
        plan_position = plan_mesh.get("position")

        #
        # Default
        #

        if database_position is None and plan_position is None:

            database_position = [0.0, 0.0, 0.0]
            plan_position = [0.0, 0.0, 0.0]

        elif database_position is None:

            stats["visual_mesh_position_errors"] += 1

            add_detail(
                audit,
                "RF007",
                f"Database position missing for '{mesh_name}'.",
                visual_mesh=mesh_name
            )

            continue

        elif plan_position is None:

            stats["visual_mesh_position_errors"] += 1

            add_detail(
                audit,
                "RF007",
                f"Plan position missing for '{mesh_name}'.",
                visual_mesh=mesh_name
            )

            continue

        #
        # Vector size
        #

        if len(database_position) != 3 or len(plan_position) != 3:

            stats["visual_mesh_position_errors"] += 1

            add_detail(
                audit,
                "RF007",
                f"Invalid position vector for '{mesh_name}'.",
                visual_mesh=mesh_name
            )

            continue

        #
        # Compare
        #

        if not compare_vectors(
                database_position,
                plan_position,
                tolerance):

            stats["visual_mesh_position_errors"] += 1

            add_detail(
                audit,
                "RF007",
                (
                    f"Visual mesh '{mesh_name}' position mismatch.\n"
                    f"Database : {database_position}\n"
                    f"Plan     : {plan_position}"
                ),
                visual_mesh=mesh_name
            )

    # --------------------------------------------------------
    # Result
    # --------------------------------------------------------

    if stats["visual_mesh_position_errors"] > 0:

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
        stats["visual_mesh_position_errors"]
    )

    if stats["visual_mesh_position_errors"] == 0:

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
        RF007 - Visual Mesh Transform
        RF008 - Collision Transform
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
    audit_rf007_visual_mesh_position(
        audit,
        database_model,
        model,
        config["audit"]["position_tolerance"]
    )
    # --------------------------------------------------------
    # RF008
    # --------------------------------------------------------

    # --------------------------------------------------------
    # RF009
    # --------------------------------------------------------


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
    logging.info("RF007 - Visual Mesh Position......%s",rf_status(stats["visual_mesh_position_errors"]))
    logging.info("RF008 - Collision Transform.......NOT EXECUTED")
    logging.info("RF009 - Relative Consistency......NOT EXECUTED")

    logging.info("")
    logging.info("Audit Result........NOT EXECUTED")

# ============================================================
# Audit 04 - World Frames
# ============================================================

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
# Main
# ============================================================
def main():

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

        # ----------------------------------------------------
        # Load input files
        # ----------------------------------------------------
        logging.info("Loading robot database...")
        database = load_json(database_file)
        database_model = build_database_index(database)

        logging.info("Loading Coppelia plan...")
        plan = load_json(plan_file)
        model = build_model_index(plan)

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