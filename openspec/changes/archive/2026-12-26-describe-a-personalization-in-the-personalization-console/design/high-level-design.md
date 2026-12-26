## Overview

Three steps: **plan** (the language model turns the sentence into an ordered list of elements), **draft** (one item at a time, in dependency order) and **approve** (the administrator saves each draft in its own page). The console keeps the plan; no element exists until it is saved.

```mermaid
flowchart TD
    subgraph Plan
        A["Administrator describes what they want"] --> B["Language model proposes a plan"]
        B --> C["Console checks types, models and fields"]
        C --> D{"Administrator reviews the plan"}
        D -->|"Edit or remove items"| C
        D -->|"Reword the sentence and propose again"| A
    end
    subgraph Draft
        D -->|"Accept"| E["Next item whose needed items are saved"]
        E --> F["Draft it for its configuration page"]
        F --> G{"Draft names only real fields?"}
        G -->|"No"| H["Item marked until corrected"]
        H --> F
    end
    subgraph Approve
        G -->|"Yes"| I["Administrator opens and changes the draft"]
        I --> J{"Saves in the page?"}
        J -->|"No"| K["Nothing created, item stays unsaved"]
        K --> I
        J -->|"Yes"| L["Element takes effect, item marked saved"]
        L --> M{"Items left?"}
        M -->|"Yes"| E
        M -->|"No"| N["Plan finished"]
        K -->|"Leaves the console"| P["Plan shown as incomplete"]
        P --> Q{"Administrator decides"}
        Q -->|"Continue"| E
        Q -->|"Keep as it is"| N
        Q -->|"Roll back"| R["Console deletes the elements of the plan after confirmation"]
        R --> A
    end
```

## Place in the Personalization Console

A box above the element cards of the Explore view; the plan opens in a panel of the same view, with the state of each item: waiting, draft ready, saved, removed or marked.
