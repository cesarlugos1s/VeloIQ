## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| key | What the secret is | text | yes | password, token, client secret, API key, private key | none |
| value | The secret | secret | yes | free; never shown or returned | none |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
| ConnectionSecret | connection_has_connection_secret_reverse | Connection | zero or more | one |
