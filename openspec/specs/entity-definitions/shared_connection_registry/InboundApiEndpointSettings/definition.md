## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| endpoint_name | Name used in the address | text | yes | lowercase letters, digits and hyphens, unique | none |
| authentication | How senders authenticate | choice | yes | hub_token, api_key | hub_token |
| max_records_per_push | Most records in one push | number | yes | 1 to 1000 | 1000 |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
| InboundApiEndpointSettings | connection_has_inbound_api_endpoint_settings_reverse | Connection | zero or one | one |
