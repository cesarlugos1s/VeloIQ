## Overview

The inventory of a question is measured before it is sent, and trimmed by Personalization Element Type.

## Components and interfaces

- `jm_config.ini`, section `[personalization_console]`, key `question_inventory_max_characters`.
- `answer_questions_about_personalizations`: trims the inventory and names the trimmed Personalization Element Types in the instructions.

## Decisions

- The limit counts characters, which needs no tokenizer of a particular language model.
- Details are left out before names, so that every Personalization Element stays known.
