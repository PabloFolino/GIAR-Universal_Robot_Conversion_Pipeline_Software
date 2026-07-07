#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
GIAR - G1 Dynamics Extractor
Step 1-1

Reads:
    - g1_config.py
    - g1_env.py

Creates:
    - 1_robot_dynamics.json
============================================================
"""

import json
import logging
import sys
import ast

from pathlib import Path

# ============================================================
# Load configuration
# ============================================================
def load_config(config_file="config.json"):

    with open(config_file, "r", encoding="utf-8") as f:

        return json.load(f)
    
# ============================================================
# Load Python module as AST
# ============================================================
def load_python_ast(filename):

    with open(filename, "r", encoding="utf-8") as f:

        source = f.read()

    return ast.parse(source)

# ============================================================
# Convert AST node to Python value
# ============================================================
def ast_to_python(node):
    #
    # Python >= 3.8  Constants
    #
    if isinstance(node, ast.Constant):
        return node.value

    #
    # List
    #
    if isinstance(node, ast.List):
        return [
            ast_to_python(item)
            for item in node.elts
        ]

    #
    # Tuple
    #
    if isinstance(node, ast.Tuple):
        return tuple(
            ast_to_python(item)
            for item in node.elts
        )

    #
    # Dictionary
    #
    if isinstance(node, ast.Dict):
        result = {}
        for key, value in zip(node.keys, node.values):
            result[
                ast_to_python(key)
            ] = ast_to_python(value)

        return result

    #
    # Unary minus
    #
    if isinstance(node, ast.UnaryOp):
        if isinstance(node.op, ast.USub):
            return -ast_to_python(node.operand)

    #
    # Name (True, False, None)
    #
    if isinstance(node, ast.Name):
         return node.id

    #
    # Unsupported
    #
    return "<unsupported>"

# ============================================================
# Build all project paths
# ============================================================
def get_paths(config):

    robot = config["robot_definition"]["robot"]

    input_root = Path(config["paths"]["input_root"])
    output_root = Path(config["paths"]["output_root"])

    robot_input = input_root / robot
    robot_output = output_root / robot

    robot_output.mkdir(parents=True, exist_ok=True)

    paths = {

        "input_root": input_root,
        "output_root": output_root,

        "robot_input": robot_input,
        "robot_output": robot_output,

        "config_file":
            robot_input /
            config["robot_definition"]["config_file"],

        "env_file":
            robot_input /
            config["robot_definition"]["env_file"],

        "database_file":
            robot_output /
            config["step11"]["output_database"],

        "log_file":
            robot_output /
            config["step11"]["output_log"]

    }

    return paths

# ============================================================
# Analyze class recursively
# ============================================================
def analyze_class_structure(class_node):

    result = {

        "attributes": [],

        "functions": [],

        "nested_classes": {}

    }

    for node in class_node.body:

        #
        # Nested class
        #
        if isinstance(node, ast.ClassDef):
            result["nested_classes"][node.name] = \
                analyze_class_structure(node)
        #
        # Function
        #
        elif isinstance(node, ast.FunctionDef):
            result["functions"].append(node.name)

        #
        # Attribute
        #
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    result["attributes"].append({
                        "name": target.id,
                        "value": ast_to_python(node.value)
                    })

    return result

# ============================================================
# Logging
# ============================================================
def setup_logging(log_file):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout)
        ]
    )

# ============================================================
# Analyze Python module
# ============================================================
def analyze_module(tree):

    report = {

        "classes": [],

        "functions": [],

        "variables": [],

        "imports": []

    }

    for node in tree.body:

        #
        # import xxx
        #

        if isinstance(node, ast.Import):

            for alias in node.names:

                report["imports"].append(alias.name)

        #
        # from xxx import yyy
        #

        elif isinstance(node, ast.ImportFrom):

            module = node.module or ""

            for alias in node.names:

                report["imports"].append(
                    f"{module}.{alias.name}"
                )

        #
        # class
        #
        elif isinstance(node, ast.ClassDef):
            report["classes"].append({
                "name": node.name,
                "structure": analyze_class_structure(node)
            })

        #
        # function
        #

        elif isinstance(node, ast.FunctionDef):

            report["functions"].append(node.name)

        #
        # variable
        #

        elif isinstance(node, ast.Assign):

            for target in node.targets:

                if isinstance(target, ast.Name):

                    report["variables"].append(target.id)

    return report

# ============================================================
# Print class tree
# ============================================================
def log_class_tree(name, structure, indent=4):

    prefix = " " * indent

    logging.info("%s%s", prefix, name)

    #
    # Attributes
    #
    for attr in structure["attributes"]:
        logging.info(
            "%s  Attribute : %s = %s",
            prefix,
            attr["name"],
            repr(attr["value"])
    )

    #
    # Functions
    #

    for func in structure["functions"]:

        logging.info(
            "%s  Function  : %s",
            prefix,
            func
        )

    #
    # Nested classes
    #

    for child_name, child in structure["nested_classes"].items():

        log_class_tree(
            child_name,
            child,
            indent + 4
        )

# ============================================================
# Module summary
# ============================================================
def log_module_summary(name, report):

    logging.info("")
    logging.info("============================================================")
    logging.info("%s", name)
    logging.info("============================================================")

    logging.info("Imports..........%d", len(report["imports"]))
    logging.info("Classes..........%d", len(report["classes"]))
    logging.info("Functions........%d", len(report["functions"]))
    logging.info("Variables........%d", len(report["variables"]))

    if report["classes"]:

        logging.info("")
        logging.info("Classes:")

        for item in report["classes"]:
            log_class_tree(
                item["name"],
                item["structure"]
            )

    if report["functions"]:

        logging.info("")
        logging.info("Functions:")

        for item in report["functions"]:

            logging.info("    %s", item)

    if report["variables"]:

        logging.info("")
        logging.info("Variables:")

        for item in report["variables"]:

            logging.info("    %s", item)

# ============================================================
# Save JSON database
# ============================================================
def save_database(database, filename):

    with open(filename, "w", encoding="utf-8") as f:

        json.dump(
            database,
            f,
            indent=4,
            ensure_ascii=False
        )

# ============================================================
# Find class
# ============================================================
def find_class(report, class_name):

    for cls in report["classes"]:

        if cls["name"] == class_name:

            return cls

    return None

# ============================================================
# Find nested class
# ============================================================
def find_nested_class(class_info, nested_name):

    #
    # Top-level class
    #

    if "structure" in class_info:

        structure = class_info["structure"]

    #
    # Already a nested class
    #

    else:

        structure = class_info

    return structure["nested_classes"].get(
        nested_name
    )
# ============================================================
# Get attribute value
# ============================================================
def get_attribute(class_info, attribute_name):

    for attr in class_info["attributes"]:

        if attr["name"] == attribute_name:

            return attr["value"]

    return None


# ============================================================
# Build Dynamics Database
# ============================================================
def extract_environment(database, cfg):

    env = find_nested_class(cfg, "env")

    if env is None:
        return

    database["environment"] = {

        "num_observations":
            get_attribute(env, "num_observations"),

        "num_privileged_observations":
            get_attribute(env, "num_privileged_obs"),

        "num_actions":
            get_attribute(env, "num_actions")

    }
def extract_control(database, cfg):

    control = find_nested_class(cfg, "control")

    if control is None:
        return

    database["control"] = {

        "control_type":
            get_attribute(control, "control_type"),

        "action_scale":
            get_attribute(control, "action_scale"),

        "decimation":
            get_attribute(control, "decimation")

    }
def extract_pd_controller(database, cfg):

    control = find_nested_class(cfg, "control")

    if control is None:
        return

    database["pd_controller"] = {

        "stiffness":
            get_attribute(control, "stiffness"),

        "damping":
            get_attribute(control, "damping")

    }
def extract_default_pose(database, cfg):

    init_state = find_nested_class(cfg, "init_state")

    if init_state is None:
        return

    database["default_pose"] = {

        "position":
            get_attribute(init_state, "pos"),

        "joint_angles":
            get_attribute(init_state, "default_joint_angles")

    }
def extract_domain_randomization(database, cfg):

    domain = find_nested_class(
        cfg,
        "domain_rand"
    )

    if domain is None:

        return

    database["domain_randomization"] = {

        "randomize_friction":
            get_attribute(domain, "randomize_friction"),

        "friction_range":
            get_attribute(domain, "friction_range"),

        "randomize_base_mass":
            get_attribute(domain, "randomize_base_mass"),

        "added_mass_range":
            get_attribute(domain, "added_mass_range"),

        "push_robots":
            get_attribute(domain, "push_robots"),

        "push_interval_s":
            get_attribute(domain, "push_interval_s"),

        "max_push_vel_xy":
            get_attribute(domain, "max_push_vel_xy")
    }
def extract_asset(database, cfg):

    asset = find_nested_class(
        cfg,
        "asset"
    )

    if asset is None:

        return

    database["asset"] = {

        "file":
            get_attribute(asset, "file"),

        "name":
            get_attribute(asset, "name"),

        "foot_name":
            get_attribute(asset, "foot_name"),

        "penalize_contacts_on":
            get_attribute(asset, "penalize_contacts_on"),

        "terminate_after_contacts_on":
            get_attribute(asset, "terminate_after_contacts_on"),

        "self_collisions":
            get_attribute(asset, "self_collisions"),

        "flip_visual_attachments":
            get_attribute(asset, "flip_visual_attachments")
    }
def extract_rewards(database, cfg):

    rewards = find_nested_class(
        cfg,
        "rewards"
    )

    if rewards is None:

        return

    scales = find_nested_class(
        rewards,
        "scales"
    )

    database["rewards"] = {

        "base_height_target":
            get_attribute(rewards, "base_height_target"),

        "soft_dof_pos_limit":
            get_attribute(rewards, "soft_dof_pos_limit"),

        "soft_dof_vel_limit":
            get_attribute(rewards, "soft_dof_vel_limit"),

        "soft_torque_limit":
            get_attribute(rewards, "soft_torque_limit"),

        "max_contact_force":
            get_attribute(rewards, "max_contact_force"),

        "only_positive_rewards":
            get_attribute(rewards, "only_positive_rewards"),

        "tracking_sigma":
            get_attribute(rewards, "tracking_sigma"),

        "reward_scales": {}
    }

    if scales is not None:

        for attr in scales["attributes"]:

            database["rewards"]["reward_scales"][
                attr["name"]
            ] = attr["value"]
def extract_ppo(database, ppo):

    if ppo is None:

        return

    database["ppo"] = {}

    #
    # Policy
    #

    policy = find_nested_class(
        ppo,
        "policy"
    )

    if policy is not None:

        database["ppo"]["policy"] = {}

        for attr in policy["attributes"]:

            database["ppo"]["policy"][
                attr["name"]
            ] = attr["value"]

    #
    # Algorithm
    #

    algorithm = find_nested_class(
        ppo,
        "algorithm"
    )

    if algorithm is not None:

        database["ppo"]["algorithm"] = {}

        for attr in algorithm["attributes"]:

            database["ppo"]["algorithm"][
                attr["name"]
            ] = attr["value"]

    #
    # Runner
    #

    runner = find_nested_class(
        ppo,
        "runner"
    )

    if runner is not None:

        database["ppo"]["runner"] = {}

        for attr in runner["attributes"]:

            database["ppo"]["runner"][
                attr["name"]
            ] = attr["value"]
def build_dynamics_database(config_report, env_report):
    cfg = find_class(
        config_report,
        "G1RoughCfg"
    )

    ppo = find_class(
        config_report,
        "G1RoughCfgPPO"
    )

    database = {

        "robot": "G1",

        "environment": {},

        "control": {},

        "pd_controller": {},

        "default_pose": {},

        "domain_randomization": {},

        "asset": {},

        "rewards": {},

        "ppo": {}

    }

    extract_environment(
        database,
        cfg
    )

    extract_control(
        database,
        cfg
    )

    extract_pd_controller(
        database,
        cfg
    )

    extract_default_pose(
        database,
        cfg
    )

    extract_domain_randomization(
        database,
        cfg
    )

    extract_asset(
        database,
        cfg
    )

    extract_rewards(
        database,
        cfg
    )

    extract_ppo(
        database,
        ppo
    )

    build_statistics(database)

    return database
def log_first(title, data):

    logging.info("")
    logging.info(title)

    if data:

        logging.info("%r", next(iter(data.items())))

    else:

        logging.info("<empty>")

# ============================================================
# Build Statistics
# ============================================================
def build_statistics(database):

    stats = {}

    #
    # Environment
    #

    stats["environment"] = len(
        database["environment"]
    )

    #
    # Control
    #

    stats["control"] = len(
        database["control"]
    )

    #
    # PD Controller
    #

    pd = database["pd_controller"]

    stats["pd_groups"] = len(pd)

    stats["stiffness_joints"] = len(
        pd.get("stiffness", {})
    )

    stats["damping_joints"] = len(
        pd.get("damping", {})
    )

    #
    # Default pose
    #

    pose = database["default_pose"]

    stats["default_pose_fields"] = len(pose)

    stats["default_joint_angles"] = len(
        pose.get("joint_angles", {})
    )

    #
    # Domain Randomization
    #

    stats["domain_randomization"] = len(
        database["domain_randomization"]
    )

    #
    # Asset
    #

    stats["asset"] = len(
        database["asset"]
    )

    #
    # Rewards
    #

    rewards = database["rewards"]

    stats["reward_fields"] = len(rewards)

    stats["reward_scales"] = len(
        rewards.get(
            "reward_scales",
            {}
        )
    )

    #
    # PPO
    #

    ppo = database["ppo"]

    stats["ppo_sections"] = len(ppo)

    stats["ppo_policy"] = len(
        ppo.get(
            "policy",
            {}
        )
    )

    stats["ppo_algorithm"] = len(
        ppo.get(
            "algorithm",
            {}
        )
    )

    stats["ppo_runner"] = len(
        ppo.get(
            "runner",
            {}
        )
    )
    #
    # Totals
    #
    stats["total_sections"] = len(database) - 2
    stats["total_fields"] = (
        stats["environment"]
        + stats["control"]
        + stats["domain_randomization"]
        + stats["asset"]
        + stats["reward_fields"]
        + stats["ppo_policy"]
        + stats["ppo_algorithm"]
        + stats["ppo_runner"]
        + stats["default_joint_angles"]
        + stats["stiffness_joints"]
        + stats["damping_joints"]
    )
    #
    # Save statistics
    #
    database["statistics"] = stats

# ============================================================
# Log Summary
# ============================================================
def log_summary(database):

    stats = database.get("statistics", {})

    logging.info("")
    logging.info("============================================================")
    logging.info("Dynamics Database Summary")
    logging.info("============================================================")

    #
    # Environment
    #

    logging.info(
        "Environment Fields...............%d",
        stats.get("environment", 0)
    )

    #
    # Control
    #

    logging.info(
        "Control Fields...................%d",
        stats.get("control", 0)
    )

    #
    # PD Controller
    #

    logging.info(
        "PD Controller Groups............%d",
        stats.get("pd_groups", 0)
    )

    logging.info(
        "Stiffness Entries...............%d",
        stats.get("stiffness_joints", 0)
    )

    logging.info(
        "Damping Entries.................%d",
        stats.get("damping_joints", 0)
    )

    #
    # Default Pose
    #

    logging.info(
        "Default Pose Fields............%d",
        stats.get("default_pose_fields", 0)
    )

    logging.info(
        "Default Joint Angles...........%d",
        stats.get("default_joint_angles", 0)
    )

    #
    # Domain Randomization
    #

    logging.info(
        "Domain Randomization...........%d",
        stats.get("domain_randomization", 0)
    )

    #
    # Asset
    #

    logging.info(
        "Asset Fields...................%d",
        stats.get("asset", 0)
    )

    #
    # Rewards
    #

    logging.info(
        "Reward Fields..................%d",
        stats.get("reward_fields", 0)
    )

    logging.info(
        "Reward Scales.................%d",
        stats.get("reward_scales", 0)
    )

    #
    # PPO
    #

    logging.info(
        "PPO Sections...................%d",
        stats.get("ppo_sections", 0)
    )

    logging.info(
        "PPO Policy Fields..............%d",
        stats.get("ppo_policy", 0)
    )

    logging.info(
        "PPO Algorithm Fields...........%d",
        stats.get("ppo_algorithm", 0)
    )

    logging.info(
        "PPO Runner Fields..............%d",
        stats.get("ppo_runner", 0)
    )

    #
    # Totals
    #

    logging.info("")
    logging.info("----------------------------------------")

    logging.info(
        "Total Sections................%d",
        stats.get("total_sections", 0)
    )

    logging.info(
        "Total Fields..................%d",
        stats.get("total_fields", 0)
    )

    logging.info("----------------------------------------")
    logging.info("Result........................PASS")
    logging.info("")

# ============================================================
# Joint Group
# ============================================================
def joint_group(joint_name):

    name = joint_name.lower()

    if "hip_yaw" in name:
        return "hip_yaw"

    if "hip_roll" in name:
        return "hip_roll"

    if "hip_pitch" in name:
        return "hip_pitch"

    if "knee" in name:
        return "knee"

    if "ankle" in name:
        return "ankle"

    if "shoulder_pitch" in name:
        return "shoulder_pitch"

    if "shoulder_roll" in name:
        return "shoulder_roll"

    if "shoulder_yaw" in name:
        return "shoulder_yaw"

    if "elbow" in name:
        return "elbow"

    if "wrist" in name:
        return "wrist"

    if "waist" in name:
        return "waist"

    return None

# ============================================================
# Build Dynamics Index
# ============================================================
def build_dynamics_index(
    database,
    robot_model=None
):

    model = {}

    # ========================================================
    # Original database
    # ========================================================

    model["database"] = database

    # ========================================================
    # Main sections
    # ========================================================

    model["environment"] = \
        database.get("environment", {})

    model["control"] = \
        database.get("control", {})

    model["pd_controller"] = \
        database.get("pd_controller", {})

    model["default_pose"] = \
        database.get("default_pose", {})

    model["domain_randomization"] = \
        database.get("domain_randomization", {})

    model["asset"] = \
        database.get("asset", {})

    model["rewards"] = \
        database.get("rewards", {})

    model["ppo"] = \
        database.get("ppo", {})

    model["statistics"] = \
        database.get("statistics", {})

    model["environment_by_name"] = model["environment"]

    model["control_by_name"] = model["control"]

    model["asset_by_name"] = model["asset"]

    model["domain_randomization_by_name"] = \
        model["domain_randomization"]


    # ========================================================
    # PD Controller
    # ========================================================

    model["stiffness"] = \
        model["pd_controller"].get(
            "stiffness",
            {}
        )

    model["damping"] = \
        model["pd_controller"].get(
            "damping",
            {}
        )

    # ========================================================
    # Default Pose
    # ========================================================

    model["joint_angles"] = \
        model["default_pose"].get(
            "joint_angles",
            {}
        )
    
    # ========================================================
    # Rewards
    # ========================================================

    model["reward_scales"] = \
        model["rewards"].get(
            "reward_scales",
            {}
        )

    # ========================================================
    # PPO
    # ========================================================

    model["ppo_policy"] = \
        model["ppo"].get(
            "policy",
            {}
        )

    model["ppo_algorithm"] = \
        model["ppo"].get(
            "algorithm",
            {}
        )

    model["ppo_runner"] = \
        model["ppo"].get(
            "runner",
            {}
        )

    # ========================================================
    # Joint Dynamics
    # ========================================================

    model["joint_dynamics"] = {}

    if robot_model is None:

        for joint_name, default_position in model["joint_angles"].items():

            group = joint_group(joint_name)

            model["joint_dynamics"][joint_name] = {

                "group": group,

                "configured": group in model["stiffness"],

                "kp": model["stiffness"].get(group),

                "kd": model["damping"].get(group),

                "default_position": default_position

            }

    else:

        #
        # Se implementará en Audit 04
        #
        pass

    # ========================================================
    # Statistics
    # ========================================================

    stats = {}

    stats["joint_angles"] = len(
        model["joint_angles"]
    )

    stats["stiffness"] = len(
        model["stiffness"]
    )

    stats["damping"] = len(
        model["damping"]
    )

    stats["reward_scales"] = len(
        model["reward_scales"]
    )

    stats["ppo_policy"] = len(
        model["ppo_policy"]
    )

    stats["ppo_algorithm"] = len(
        model["ppo_algorithm"]
    )

    stats["ppo_runner"] = len(
        model["ppo_runner"]
    )

    stats["joint_dynamics"] = len(
        model["joint_dynamics"]
    )

    model["index_statistics"] = stats

    # ========================================================
    # Log
    # ========================================================

    logging.info("")
    logging.info("Dynamics Index Summary")
    logging.info("----------------------------------------")

    logging.info(
        "Joint Angles..........%d",
        stats["joint_angles"]
    )

    logging.info(
        "Stiffness Entries.....%d",
        stats["stiffness"]
    )

    logging.info(
        "Damping Entries.......%d",
        stats["damping"]
    )

    logging.info(
        "Reward Scales.........%d",
        stats["reward_scales"]
    )

    logging.info(
        "PPO Policy............%d",
        stats["ppo_policy"]
    )

    logging.info(
        "PPO Algorithm.........%d",
        stats["ppo_algorithm"]
    )

    logging.info(
        "PPO Runner............%d",
        stats["ppo_runner"]
    )

    logging.info(
        "Joint Dynamics.......%d",
        stats["joint_dynamics"]
    )

    logging.info("")
    logging.info("Dynamics Index built successfully.")

    return model

# ============================================================
# Main
# ============================================================
def main():

    config = load_config()

    paths = get_paths(config)

    setup_logging(paths["log_file"])

    logging.info("")
    logging.info("============================================================")
    logging.info("GIAR - Dynamics Extractor")
    logging.info("============================================================")
    logging.info("")

    #
    # Verify files
    #
    if not paths["config_file"].exists():
        raise FileNotFoundError(paths["config_file"])
    if not paths["env_file"].exists():
        raise FileNotFoundError(paths["env_file"])
    logging.info("Config File.......%s", paths["config_file"])
    logging.info("Environment File..%s", paths["env_file"])

    #
    # Read AST
    #
    config_tree = load_python_ast(
        paths["config_file"]
    )
    env_tree = load_python_ast(
        paths["env_file"]
    )
    #
    # Analyze
    #
    config_report = analyze_module(
        config_tree
    )
    env_report = analyze_module(
        env_tree
    )

    #
    # Test API
    #
    cfg = find_class(
        config_report,
        "G1RoughCfg"
    )
    if cfg is None:
        logging.error("Class G1RoughCfg not found.")
    else:
        control = find_nested_class(
            cfg,
            "control"
        )
        env = find_nested_class(
            cfg,
            "env"
        )
        init_state = find_nested_class(
            cfg,
            "init_state"
        )
        logging.info("")
        logging.info("============================================================")
        logging.info("API TEST")
        logging.info("============================================================")
        logging.info(
            "Control Type......%s",
            get_attribute(control, "control_type")
        )
        logging.info(
            "Action Scale......%s",
            get_attribute(control, "action_scale")
        )
        logging.info(
            "Decimation........%s",
            get_attribute(control, "decimation")
        )
        logging.info(
            "Stiffness.........%r",
            get_attribute(control, "stiffness")
        )
        logging.info(
            "Damping...........%r",
            get_attribute(control, "damping")
        )
        logging.info(
            "Num Actions.......%s",
            get_attribute(env, "num_actions")
        )
        logging.info(
            "Num Observations..%s",
            get_attribute(env, "num_observations")
        )
        logging.info(
            "Default Pose......%r",
            get_attribute(init_state, "default_joint_angles")
        )

    #
    # Log
    #
    log_module_summary(
        "g1_config.py",
        config_report
    )
    log_module_summary(
        "g1_env.py",
        env_report
    )

    #
    # Build Dynamics Database
    #
    database = build_dynamics_database(
        config_report,
        env_report
    )
    #
    # Build Dynamics Index
    #
    model = build_dynamics_index(
        database
    )

    #
    # Save
    #
    save_database(
        database,
        paths["database_file"]
    )

    log_first("FIRST STIFFNESS", model["stiffness"])

    log_first("FIRST DAMPING", model["damping"])

    log_first("FIRST REWARD SCALE", model["reward_scales"])

    log_first("FIRST JOINT ANGLE", model["joint_angles"])

    log_first("FIRST PPO POLICY", model["ppo_policy"])

    log_first("FIRST JOINT DYNAMICS", model["joint_dynamics"])

    #
    # Summary
    #
    log_summary(database)

    logging.info("")
    logging.info("Dynamics database created successfully.")
    logging.info("")
    logging.info("Done.")
   

# ============================================================

if __name__ == "__main__":

    main()

