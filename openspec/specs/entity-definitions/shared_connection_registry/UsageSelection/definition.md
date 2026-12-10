## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| item_kind | Kind of shared item | choice | yes | api_operation, connection, webhook_subscription, job_type, business_rule_set, database_connection | none |
| item_id | The shared item | reference | yes | an existing item of that kind | none |
| usage | Who may use the item | choice | yes | ai_agents, integration_hub | none |
| is_enabled | Whether the usage may use the item | yes or no | yes | true, false | false |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
