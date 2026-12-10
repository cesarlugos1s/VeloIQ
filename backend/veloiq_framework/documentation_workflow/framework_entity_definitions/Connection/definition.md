## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| name | Unique name of the connection | text | yes | free text, unique | none |
| endpoint_type | Kind of endpoint | choice | yes | rest_api, file, sftp_folder, database, outgoing_webhook, incoming_webhook, incoming_api_endpoint, and the endpoint types of installed packs | none |
| is_enabled | Whether flows can use it | yes or no | yes | true, false | true |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
| Connection | connection_has_connection_secret | ConnectionSecret | one | zero or more |
| Connection | connection_has_operation | Operation | one | zero or more |
| Connection | connection_has_rest_connection_settings | RestConnectionSettings | one | zero or one |
| Connection | connection_has_file_connection_settings | FileConnectionSettings | one | zero or one |
| Connection | connection_has_database_connection_settings | DatabaseConnectionSettings | one | zero or one |
| Connection | connection_has_webhook_endpoint_settings | WebhookEndpointSettings | one | zero or one |
| Connection | connection_has_inbound_api_endpoint_settings | InboundApiEndpointSettings | one | zero or one |
