#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
====================================================
STEP 4 - COPPELIA BUILDER (v0.1)
====================================================

Objetivo:

Crear la jerarquía completa del robot en CoppeliaSim
utilizando únicamente:

    3_coppelia_plan.json

NO crea STL.
NO crea colisiones.
NO crea sensores.

Sólo:

    Root
    Bodies
    Joints
    Jerarquía

====================================================
"""

import json
import logging
from pathlib import Path

from coppeliasim_zmqremoteapi_client import (
    RemoteAPIClient
)


# ====================================================
# CONFIG
# ====================================================
ROOT_DIR = Path(__file__).resolve().parent

CONFIG_FILE = (
    ROOT_DIR /
    "config.json"
)

def load_config():

    with open(
        CONFIG_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)
def build_paths(
    config
):

    robot_name = (
        config["robot_definition"]["robot"]
    )

    output_dir = (
        ROOT_DIR
        / config["paths"]["output_root"]
        / robot_name
    )

    return {

        "output_dir":
            output_dir,

        "plan_file":
            output_dir
            /config["step3"]["coppelia_plan_file"],

        "scene_check_file":
            output_dir
            / config["step4"]["scene_check_file"]
    }


# ====================================================
# LOGGER
# ====================================================
def setup_logger(config):

    log_level = (
        config["config_environment"]
              ["log_level"]
    )

    logging.basicConfig(
        level=getattr(
            logging,
            log_level
        ),
        format=
        "[%(asctime)s] [%(levelname)s] %(message)s"
    )

    return logging.getLogger(
        "CoppeliaBuilder"
    )

# ====================================================
# JSON
# ====================================================
def load_json(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)

# ====================================================
# COPPELIA
# ====================================================
def connect_coppelia():

    client = RemoteAPIClient()

    sim = client.require("sim")

    return sim

# ====================================================
# ROOT
# ====================================================
def create_root(
    sim,
    robot_name
):

    root = sim.createDummy(
        0.05
    )

    sim.setObjectAlias(
        root,
        robot_name
    )

    return root


# ====================================================
# BODIES
# ====================================================
def create_body_nodes(
    sim,
    plan,
    runtime,
    logger
):

    count = 0

    for body_name in plan["bodies"]:

        handle = sim.createDummy(
            0.01
        )

        sim.setObjectAlias(
            handle,
            body_name
        )

        runtime["bodies"][
            body_name
        ] = handle

        count += 1

    logger.info(
        f"Bodies created: {count}"
    )

# ====================================================
# JOINTS
# ====================================================
def create_joint_nodes(
    sim,
    plan,
    runtime,
    logger
):

    count = 0

    for body_name, body in \
            plan["bodies"].items():

        for joint in body["joints"]:

            joint_name = (
                joint["name"]
            )

            joint_handle = (
                sim.createJoint(
                    sim.joint_revolute_subtype,
                    sim.jointmode_dynamic,
                    0
                )
            )

            sim.setObjectAlias(
                joint_handle,
                joint_name
            )

            runtime["joints"][
                joint_name
            ] = joint_handle

            count += 1

    logger.info(
        f"Joints created: {count}"
    )

# ====================================================
# DELETE OLD ROBOT
# ====================================================
def remove_tree(
    sim,
    handle
):
    """
    Elimina un objeto y todos
    sus descendientes.
    """

    children = sim.getObjectsInTree(
        handle,
        sim.handle_all,
        1
    )

    #
    # eliminar hojas primero
    #

    for child in reversed(children):

        if child != handle:

            try:

                sim.removeObject(
                    child
                )

            except Exception:
                pass

    #
    # eliminar raíz
    #

    sim.removeObject(
        handle
    )
def delete_existing_robot(
    sim,
    robot_name,
    logger
):

    try:

        handle = sim.getObject(
            f"/{robot_name}"
        )

    except Exception:

        handle = -1

    if handle == -1:

        logger.info(
            f"{robot_name} not found"
        )

        return

    logger.info(
        f"Deleting existing robot "
        f"{robot_name}"
    )

    remove_tree(
        sim,
        handle
    )

# ====================================================
# HIERARCHY
# ====================================================
def build_hierarchy(
    sim,
    plan,
    runtime,
    root_handle,
    logger
):

    for body_name, body in \
            plan["bodies"].items():

        body_handle = (
            runtime["bodies"]
            [body_name]
        )

        parent_name = (
            body["parent"]
        )

        #
        # BODY ROOT
        #

        if parent_name is None:

            sim.setObjectParent(
                body_handle,
                root_handle,
                True
            )

            continue

        #
        # JOINT
        #

        if len(body["joints"]) == 0:

            sim.setObjectParent(
                body_handle,
                runtime["bodies"][
                    parent_name
                ],
                True
            )

            continue

        joint_name = (
            body["joints"][0]
            ["name"]
        )

        joint_handle = (
            runtime["joints"]
            [joint_name]
        )

        parent_body_handle = (
            runtime["bodies"]
            [parent_name]
        )

        #
        # parent_body
        #     └ joint
        #

        sim.setObjectParent(
            joint_handle,
            parent_body_handle,
            True
        )

        #
        # joint
        #    └ body
        #

        sim.setObjectParent(
            body_handle,
            joint_handle,
            True
        )

    logger.info(
        "Hierarchy built"
    )

# ====================================================
# TRANSLATE POSITION & ORIENTATION
# ====================================================
# ====================================================
# APPLY TRANSFORMS
# ====================================================
# ====================================================
# APPLY TRANSFORMS
# EXPERIMENTAL:
# Frame lives in JOINT
# ====================================================
# ====================================================
# APPLY TRANSFORMS
#
# BODY  -> own transform
# JOINT -> parent body transform
#
# ====================================================
# ====================================================
# APPLY TRANSFORMS
#
# BODY  -> own transform
# JOINT -> parent body transform
#
# Experimental version
# ====================================================
def apply_transforms(
    sim,
    plan,
    runtime,
    logger
):

    body_count = 0
    joint_count = 0

    #
    # PASS 1
    # BODY TRANSFORMS
    #

    for body_name, body in \
            plan["bodies"].items():

        transform = body.get(
            "transform"
        )

        if not transform:
            continue

        body_handle = (
            runtime["bodies"]
            [body_name]
        )

        position = transform.get(
            "position"
        )

        orientation = transform.get(
            "orientation"
        )

        #
        # POSITION
        #

        if position is not None:

            sim.setObjectPosition(
                body_handle,
                -1,
                position
            )

        #
        # ORIENTATION
        #

        if (
            orientation is not None
            and
            orientation.get("type")
            == "quat"
        ):

            quat = orientation.get(
                "value"
            )

            if quat:

                sim.setObjectQuaternion(
                    body_handle,
                    -1,
                    quat
                )

        body_count += 1

    #
    # PASS 2
    # JOINT TRANSFORMS
    #
    # Joint inherits the transform
    # of the parent body.
    #

    for body_name, body in \
            plan["bodies"].items():

        transform = body.get(
            "transform"
        )

        if not transform:
            continue

        position = transform.get(
            "position"
        )

        orientation = transform.get(
            "orientation"
        )

        for joint in body.get(
            "joints",
            []
        ):

            joint_name = (
                joint["name"]
            )

            joint_handle = (
                runtime["joints"]
                [joint_name]
            )

            #
            # POSITION
            #

            if position is not None:

                sim.setObjectPosition(
                    joint_handle,
                    -1,
                    position
                )

            #
            # ORIENTATION
            #

            if (
                orientation is not None
                and
                orientation.get("type")
                == "quat"
            ):

                quat = orientation.get(
                    "value"
                )

                if quat:

                    sim.setObjectQuaternion(
                        joint_handle,
                        -1,
                        quat
                    )

            logger.debug(
                f"{joint_name} <- {body_name}"
            )

            joint_count += 1

    logger.info(
        f"Bodies transformed: "
        f"{body_count}"
    )

    logger.info(
        f"Joints transformed: "
        f"{joint_count}"
    )


# ====================================================
# CHECK THE ROBOT GENERATED IN A SCENE
# generates the file 4_check_scene_state.json
# ====================================================
def check_scene_state(
    sim,
    runtime,
    output_file,
    logger
):

    scene_state = {

        "bodies": {},

        "joints": {}
    }

    #
    # BODIES
    #

    for body_name, handle in \
            runtime["bodies"].items():

        parent_handle = (
            sim.getObjectParent(
                handle
            )
        )

        parent_name = None

        if parent_handle != -1:

            try:

                parent_name = (
                    sim.getObjectAlias(
                        parent_handle
                    )
                )

            except Exception:

                pass

        scene_state[
            "bodies"
        ][
            body_name
        ] = {

            "handle":
                handle,

            "parent":
                parent_name,

            "position":
                sim.getObjectPosition(
                    handle,
                    -1
                ),

            "quaternion":
                sim.getObjectQuaternion(
                    handle,
                    -1
                )
        }

    #
    # JOINTS
    #

    for joint_name, handle in \
            runtime["joints"].items():

        parent_handle = (
            sim.getObjectParent(
                handle
            )
        )

        parent_name = None

        if parent_handle != -1:

            try:

                parent_name = (
                    sim.getObjectAlias(
                        parent_handle
                    )
                )

            except Exception:

                pass

        scene_state[
            "joints"
        ][
            joint_name
        ] = {

            "handle":
                handle,

            "parent":
                parent_name,

            "position":
                sim.getObjectPosition(
                    handle,
                    -1
                ),

            "quaternion":
                sim.getObjectQuaternion(
                    handle,
                    -1
                )
        }

    #
    # SAVE
    #

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            scene_state,
            f,
            indent=4
        )

    logger.info(
        f"Scene check saved:\n"
        f"{output_file}"
    )

# ====================================================
# MAIN
# ====================================================
def main():
    config = load_config()
    logger = setup_logger(config)

    logger.info(
        "===================================="
    )

    logger.info(
        "STEP 4 - COPPELIA BUILDER"
    )

    logger.info(
        "===================================="
    )


    # LOAD PLAN
    paths = build_paths(
        config
    )

    plan = load_json(
        paths["plan_file"]
    )


    # CONNECT TO COPPELIASIM
    sim = connect_coppelia()

    # DELETE OLD ROBOT , IF EXISTS
    delete_existing_robot(
        sim,
        plan["robot"],
        logger
    )

    # RUNTIME
    runtime = {

        "bodies": {},

        "joints": {}
    }

    # ROOT
    root_handle = create_root(
        sim,
        plan["robot"]
    )

    # BODIES
    create_body_nodes(
        sim,
        plan,
        runtime,
        logger
    )

    # JOINTS
    create_joint_nodes(
        sim,
        plan,
        runtime,
        logger
    )

    apply_transforms(
        sim,
        plan,
        runtime,
        logger
    )

    # HIERARCHY
    build_hierarchy(
        sim,
        plan,
        runtime,
        root_handle,
        logger
    )





    check_scene_state(
        sim,
        runtime,
        paths["scene_check_file"],
        logger
    )

    logger.info(
        "Builder finished"
    )


if __name__ == "__main__":

    main()