## Overview

Only the name of the metadata key changes, from `priority` to `x-priority`.

## Components and interfaces

- `record_priority_of_a_change.py`: the key constant becomes `x-priority`; reading falls back to the earlier `priority`; writing removes the earlier key.

## Decisions

- Reading the earlier key means no existing change has to be edited.
