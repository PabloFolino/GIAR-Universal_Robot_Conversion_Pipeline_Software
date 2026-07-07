#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
=========================================================
GIAR - STEP 2A
COPPELIA MODEL PLAN ANALYZER
=========================================================

Input:
    output/<robot>/1_robot_database.json

Output:
    output/<robot>/2_geom_analysis.json

Purpose:
    Analyze MuJoCo geom usage before creating
    the CoppeliaSim conversion plan.
=========================================================
"""

import json
import logging

from pathlib import Path

from collections import (
    Counter,
    defaultdict
)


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

        "log_file":
            output_dir /
            "2_Coppelia_Model_Plan_Analyze.log"
    }

# =========================================================
# LOGGER
# =========================================================
def setup_logger(log_file):

    logger = logging.getLogger(
        "GeomAnalysis"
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

    logger.addHandler(
        file_handler
    )

    return logger

# =========================================================
# DATABASE
# =========================================================
def load_database(database_file):

    with open(
        database_file,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)


# =========================================================
# UTILS
# =========================================================
def convert_nested_counter(matrix):

    result = {}

    for key, counter in matrix.items():

        result[key] = dict(counter)

    return result

# =========================================================
# ANALYSIS
# =========================================================
def analyze_geoms(
    database,
    logger
):

    geom_types = Counter()

    groups = Counter()

    contypes = Counter()

    conaffinities = Counter()

    body_geom_count = Counter()
    
    body_geom_details = defaultdict(list)

    collision_candidates = []

    type_group_matrix = defaultdict(
        Counter
    )

    type_contype_matrix = defaultdict(
        Counter
    )

    type_conaffinity_matrix = defaultdict(
        Counter
    )

    total_geoms = 0

    mesh_geoms = 0

    primitive_geoms = 0

    # -----------------------------------------
    # MAIN LOOP
    # -----------------------------------------

    for geom_name, geom in \
            database["geoms"].items():

        total_geoms += 1

        geom_type = geom.get(
            "type"
        )

        if geom_type is None:

            geom_type = "implicit"

        geom_types[
            geom_type
        ] += 1

        if geom_type == "mesh":

            mesh_geoms += 1

        else:

            primitive_geoms += 1

        group = str(
            geom.get(
                "group",
                "None"
            )
        )

        contype = str(
            geom.get(
                "contype",
                "None"
            )
        )

        conaffinity = str(
            geom.get(
                "conaffinity",
                "None"
            )
        )

        groups[
            group
        ] += 1

        contypes[
            contype
        ] += 1

        conaffinities[
            conaffinity
        ] += 1

        type_group_matrix[
            geom_type
        ][
            group
        ] += 1

        type_contype_matrix[
            geom_type
        ][
            contype
        ] += 1

        type_conaffinity_matrix[
            geom_type
        ][
            conaffinity
        ] += 1

        body_name = geom.get(
            "body",
            "unknown"
        )

        body_geom_details[
            body_name
        ].append({

            "geom":
                geom_name,

            "type":
                geom_type,

            "group":
                group,

            "contype":
                contype,

            "conaffinity":
                conaffinity,

            "mesh":
                geom.get(
                    "mesh"
                )
        })

        body_geom_count[
            body_name
        ] += 1

        try:

            if (
                int(
                    geom.get(
                        "contype",
                        0
                    )
                ) > 0
                or
                int(
                    geom.get(
                        "conaffinity",
                        0
                    )
                ) > 0
            ):

                collision_candidates.append(
                    geom_name
                )

        except Exception:

            pass

    # -----------------------------------------
    # LOG
    # -----------------------------------------

    logger.info(
        "===================================="
    )

    logger.info(
        "GEOM ANALYSIS"
    )

    logger.info(
        "===================================="
    )

    logger.info(
        f"Total geoms: {total_geoms}"
    )

    logger.info(
        f"Mesh geoms: {mesh_geoms}"
    )

    logger.info(
        f"Primitive geoms: "
        f"{primitive_geoms}"
    )

    logger.info("")

    logger.info(
        f"Geom types: "
        f"{dict(geom_types)}"
    )

    logger.info(
        f"Groups: "
        f"{dict(groups)}"
    )

    logger.info(
        f"Contype: "
        f"{dict(contypes)}"
    )

    logger.info(
        f"Conaffinity: "
        f"{dict(conaffinities)}"
    )

    logger.info("")
    logger.info(
        "TYPE × GROUP"
    )

    for geom_type, data in \
            type_group_matrix.items():

        logger.info(
            f"{geom_type}: "
            f"{dict(data)}"
        )

    logger.info("")
    logger.info(
        "TYPE × CONTYPE"
    )

    for geom_type, data in \
            type_contype_matrix.items():

        logger.info(
            f"{geom_type}: "
            f"{dict(data)}"
        )

    logger.info("")
    logger.info(
        "TYPE × CONAFFINITY"
    )

    logger.info("")
    logger.info(
        "BODY GEOM DETAILS"
    )

    for body_name, geoms in \
            body_geom_details.items():

        logger.info("")

        logger.info(
            f"{body_name}"
        )

        for geom_info in geoms:

            logger.info(
                f"    "
                f"{geom_info['geom']} | "
                f"type={geom_info['type']} | "
                f"group={geom_info['group']} | "
                f"mesh={geom_info['mesh']}"
            )

    for geom_type, data in \
            type_conaffinity_matrix.items():

        logger.info(
            f"{geom_type}: "
            f"{dict(data)}"
        )

    # -----------------------------------------
    # RETURN
    # -----------------------------------------

    return {

        "summary": {

            "total_geoms":
                total_geoms,

            "mesh_geoms":
                mesh_geoms,

            "primitive_geoms":
                primitive_geoms
        },

        "geom_types":
            dict(geom_types),

        "groups":
            dict(groups),

        "contype":
            dict(contypes),

        "conaffinity":
            dict(conaffinities),

        "type_group_matrix":
            convert_nested_counter(
                type_group_matrix
            ),

        "type_contype_matrix":
            convert_nested_counter(
                type_contype_matrix
            ),

        "type_conaffinity_matrix":
            convert_nested_counter(
                type_conaffinity_matrix
            ),

        "body_geom_count":
            dict(
                body_geom_count
            ),

        "body_geom_details":
            dict(
                body_geom_details
            ),

        "collision_candidates":
            collision_candidates
    }


# =========================================================
# SAVE
# =========================================================
def save_analysis(
    analysis,
    analysis_file
):

    with open(
        analysis_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            analysis,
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

    database = load_database(
        paths["database_file"]
    )

    analysis = analyze_geoms(
        database,
        logger
    )

    save_analysis(
        analysis,
        paths["analysis_file"]
    )


if __name__ == "__main__":

    main()