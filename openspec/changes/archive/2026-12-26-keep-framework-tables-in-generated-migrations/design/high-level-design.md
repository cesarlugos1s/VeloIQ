## Overview

The migration command edits only the file it has just generated.

## Components and interfaces

`veloiq_framework/cli/protect_framework_tables_in_migrations.py`, called by `veloiq db migrate`.

## Decisions

Editing the generated file, not filtering in `env.py`, also protects the applications whose `env.py` is old.
