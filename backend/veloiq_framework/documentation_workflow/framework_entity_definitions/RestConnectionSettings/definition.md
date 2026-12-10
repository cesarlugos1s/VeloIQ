## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| base_url | Address of the API | text | yes | a web address | none |
| authentication | How the connection authenticates | choice | yes | none, user_name_and_password, bearer_token, api_key_header, api_key_query, oauth2_client_credentials, login_token | none |
| oauth_token_url | Address that issues OAuth tokens | text | for OAuth | a web address | none |
| oauth_client_id | OAuth client identifier | text | for OAuth | free text | none |
| oauth_scope | OAuth scope | text | no | free text | none |
| paging | How results are paged | choice | yes | none, offset, page_number, cursor, json_link, header_link | none |
| timeout_seconds | Seconds to wait for an answer | number | yes | 1 to 300 | 30 |
| is_tls_verified | Check the server certificate | yes or no | yes | true, false | true |
| rate_limit_per_second | Most calls per second | number | no | 1 or more | no limit |
| user_name | User name of basic authentication or of the login | text | for user_name_and_password and login_token | free text | none |
| api_key_header_name | Header that carries the API key | text | for api_key_header | a header name | X-API-Key |
| api_key_query_parameter_name | Query parameter that carries the API key | text | for api_key_query | a parameter name | api_key |
| login_path | Path of the login call on the base address | text | for login_token | a path | none |
| login_user_field | Field of the login body that holds the user name | text | for login_token | a field name | username |
| login_password_field | Field of the login body that holds the password | text | for login_token | a field name | password |
| login_token_path | Where the answer to the login holds the token | text | for login_token | a dotted path in the answer | access_token |
| page_size | Records asked for in each page | number | no | 1 or more | 100 |
| page_size_parameter | Query parameter that carries the page size | text | no | a parameter name | none |
| page_parameter | Query parameter that moves to the next page: the offset or the page number | text | for offset and page_number | a parameter name | none |
| first_page_number | Number of the first page | number | no | 0 or more | 1 |
| cursor_parameter | Query parameter that carries the cursor | text | for cursor | a parameter name | none |
| next_cursor_path | Where the answer holds the cursor of the next page | text | for cursor | a dotted path in the answer | none |
| next_link_path | Where the answer holds the address of the next page | text | for json_link | a dotted path in the answer | none |
| maximum_pages | Most pages one read follows | number | no | 1 to 10000 | 100 |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
| RestConnectionSettings | connection_has_rest_connection_settings_reverse | Connection | zero or one | one |
