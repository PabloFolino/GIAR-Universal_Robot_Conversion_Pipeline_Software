# GIAR Universal Robot Conversion Pipeline (GURCP)
UTN-FRBA-GIAR

> **An engineering framework for converting MuJoCo robot models into fully validated CoppeliaSim dynamic models.**

![Status](https://img.shields.io/badge/status-under%20development-orange)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

---

# Overview

The **GIAR Universal Robot Conversion Pipeline (GURCP)** is an engineering framework developed by the **Grupo de Inteligencia Artificial y Robótica (GIAR)** to automatically convert robots originally modeled in **MuJoCo** into fully functional **CoppeliaSim** dynamic models.

Unlike traditional importers, **GURCP does not perform a direct XML conversion**.

Instead, the pipeline decomposes the conversion into several independent engineering stages, each producing an intermediate representation that can be inspected and automatically validated before proceeding to the next stage.

This methodology dramatically improves:

- Reliability
- Repeatability
- Traceability
- Debugging
- Extensibility

The current implementation uses the **Unitree G1 Humanoid Robot** as the reference platform, although the architecture has been designed to support any MuJoCo robot.

---

# Main Features

✔ Automatic MuJoCo XML parsing

✔ Robot database generation

✔ Dynamics extraction

✔ Automatic CoppeliaSim planning

✔ Dynamic model construction

✔ Automatic validation system

✔ Engineering reports

✔ Modular architecture

✔ Robot independent

---

# Pipeline Architecture

```
                    MuJoCo Robot

                         │
                         ▼

               Robot XML Description

                         │
                         ▼

                1_Extractor_XML.py

                         │
                         ▼

               Robot Database (.json)

                         │
                         ▼

          1-1_Extractor_Dynamics.py

                         │
                         ▼

             Robot Dynamics (.json)

                         │
                         ▼

     2_Coppelia_Model_Plan_Analyzer.py

                         │
                         ▼

             Geometry Analysis

                         │
                         ▼

      3_Coppelia_Model_Plan_Build.py

                         │
                         ▼

            Coppelia Conversion Plan

                         │
                         ▼

            4_Coppelia_Builder.py

                         │
                         ▼

           CoppeliaSim Robot (.ttm)

                         │
                         ▼

    3-1_Coppelia_Kinematics_Check.py

                         │
                         ▼

             Validation Report
```

---

# Repository Organization

```
GIAR-Universal_Robot_Conversion_Pipeline_Software/

│
├── config.json
│
├── input/
│
│   └── G1/
│
├── output/
│
│   └── G1/
│
├── 1_Extractor_XML.py
├── 1-1_Extractor_Dynamics.py
├── 2_Coppelia_Model_Plan_Analyzer.py
├── 3_Coppelia_Model_Plan_Build.py
├── 3-1_Coppelia_Kinematics_Check.py
├── 4_Coppelia_Builder.py
│
├── logs/
│
└── README.md
```

---

# Software Architecture

The pipeline has been divided into six major stages.

| Stage | Description |
|---------|-------------|
| XML Extraction | Reads the MuJoCo XML model and builds the Robot Database. |
| Dynamics Extraction | Extracts controller parameters, gains, limits and default poses. |
| Planning | Generates an intermediate Coppelia conversion plan. |
| Building | Creates the CoppeliaSim dynamic model. |
| Validation | Verifies every conversion stage through automated audits. |
| Reporting | Generates engineering reports and validation summaries. |

---

# Current Robot

Current supported robot

| Robot | Status |
|---------|:------:|
| Unitree G1 | ✅ |

Future planned robots

- Unitree H1
- Unitree Go2
- Unitree B2

---

# Development Progress

## Core Pipeline

| Module | Status |
|------------------------------|:------:|
| XML Extractor | ✅ |
| Dynamics Extractor | ✅ |
| Geometry Analyzer | ✅ |
| Model Planner | ✅ |
| Builder | 🚧 |
| Validation System | 🚧 |

---

## Validation System

| Audit | Status |
|---------|:------:|
| KT - Kinematic Tree | ✅ |
| RF - Relative Frames | ✅ |
| DY001 | ✅ |
| DY002 | ✅ |
| DY003 | ✅ |
| DY004 | ✅ |
| DY005 | 🚧 |
| DY006 | ⏳ |
| Assets | ⏳ |
| Final Consistency | ⏳ |

---

# Project Philosophy

GURCP follows an engineering philosophy rather than a simple file conversion approach.

Every stage produces a structured intermediate representation that can be independently validated.

This methodology allows developers to verify the correctness of the conversion before generating the final robot.

The resulting pipeline is easier to debug, maintain and extend than traditional importers.

---

# Documentation

The complete technical documentation is maintained in the companion repository:

**GIAR_MuJoCo_Coppelia_Manual**

The documentation includes:

- MuJoCo philosophy
- CoppeliaSim philosophy
- Complete software architecture
- JSON specifications
- Design decisions
- Universal conversion rules
- Lessons learned
- Technical references

---

# Dependencies

Main software used during development

- Python 3.10+
- MuJoCo
- CoppeliaSim
- Unitree RL Gym
- Unitree SDK2

---

# References

## MuJoCo

https://github.com/google-deepmind/mujoco

https://mujoco.readthedocs.io

---

## CoppeliaSim

https://www.coppeliarobotics.com

---

## Unitree

https://www.unitree.com

https://github.com/unitreerobotics/unitree_rl_gym

https://github.com/unitreerobotics/unitree_sdk2

---

# Roadmap

- Complete Builder
- Complete Dynamics Extraction
- Complete Validation System
- Automatic TTM generation
- Support additional robots
- ROS2 integration

---

# License

Copyright © GIAR

This project is being developed by the **Grupo de Inteligencia Artificial y Robótica (GIAR)**.

All rights reserved.
