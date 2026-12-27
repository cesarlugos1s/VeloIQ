## Overview

Four providers of the console gain a details function.

## Components and interfaces

`describe_personalization_elements` of each provider.

## Decisions

- Read only when a question is asked, so listing stays as cheap as today.
- Only the listed contents are sent, so a new stored setting is not sent by accident.
