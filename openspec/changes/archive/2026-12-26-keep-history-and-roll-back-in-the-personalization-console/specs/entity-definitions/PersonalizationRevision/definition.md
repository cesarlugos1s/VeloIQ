## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| element_type_key | The kind of Personalization Element | text | yes | free | none |
| element_key | The key that names the element in every environment | text | yes | free | none |
| element_name | The name shown for the element | text | yes | free | none |
| operation | What happened to the element | choice | yes | existing, created, changed, deleted, restored | none |
| definition_json | The element after the operation; for a deletion, the element as it was. It holds no secret | text | yes | free | none |
| model_names_json | The models the element names | text | yes | free | [] |
| field_names_json | The fields the element named that existed then | text | yes | free | [] |
| user_name | Who made the change | text | yes | free | none |
| is_drafted_by_language_model | Whether a language model drafted it | yes or no | yes | yes, no | no |
| created_at | When the revision was kept | date and time | yes | free | none |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
