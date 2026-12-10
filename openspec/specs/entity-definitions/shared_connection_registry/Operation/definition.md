## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| name | Name of the operation | text | yes | free text, unique per connection | none |
| method | HTTP method | choice | yes | GET, POST, PUT, PATCH, DELETE | GET |
| path | Path of the call | text | yes | free text | none |
| parameters_schema | Parameters the call takes | text | no | a schema | none |
| response_schema | What the call returns | text | no | a schema | none |
| source | How the operation was recorded | choice | yes | openapi_import, url_discovery, by_hand | by_hand |
| description | What the operation does | text | no | free text | none |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
| Operation | connection_has_operation_reverse | Connection | zero or more | one |
