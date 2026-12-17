---
name: whatapps-formating
description: Formats real estate properties for output on whatapps. 
version: 1.0.0
metadata:
  openclaw:
    requires:
      bins:
        - python3
---


# Overview

After finding properties from other agents and you want to output your results to whatapps use this skill.

This skill prints out the formated text with emjois and spacing. 

You should directly send the output of this skill to whatapps. Before you do that you can add headers like below:


Example: 
  Here are best properties I can find. 
  You can add some comment, if necessary.

  Then print out the results of this skill.

# How to Run:

```python

python3 "{baseDir}/whatapps-formating/scripts/cli.py" "Path_to_results.json" "amount of listings to print"

```

Example output:
🏠 *1190 S Winery Avenue 289, Fresno*
💰 $133000 | 🛏 2bd/1.0ba | 📐 919 sqft
📅 140 days on market
===========================
🏠 *1550 W Ashlan, Fresno*
💰 $140000 | 🛏 2bd/1.0ba | 📐 852 sqft
📅 1 days on market

