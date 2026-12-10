## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| direction | Whether the hub receives or sends | choice | yes | incoming, outgoing | incoming |
| endpoint_name | Name used in the address of an incoming webhook | text | for incoming | lowercase letters, digits and hyphens, unique | none |
| target_url | Where an outgoing webhook is sent | text | for outgoing | a web address | none |
| signature_header | Header that carries the signature | text | yes | free text | X-IH-Signature |
| event_types | Events an outgoing webhook sends | text | for outgoing | event types, or all | all |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
| WebhookEndpointSettings | connection_has_webhook_endpoint_settings_reverse | Connection | zero or one | one |
