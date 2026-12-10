## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| database_type | Kind of database | choice | yes | postgres, mysql, mariadb, sqlite, mssql, oracle, db2, informix, snowflake, duckdb, clickhouse, bigquery | none |
| host | Database server | text | for databases that run on a server | a host name | none |
| port | Database port | number | no | 1 to 65535 | the database's usual port |
| database_name | Database to use (the file for SQLite and DuckDB) | text | yes | free text | none |
| username | Database user | text | for databases that run on a server | free text | none |
| is_read_only | Only reads are allowed | yes or no | yes | true, false | true |
| query_timeout_seconds | Seconds before a query stops | number | yes | 1 to 600 | 60 |
| max_rows_per_run | Most rows read in one run | number | yes | 1 or more | 100000 |
| cursor_column | Column that marks new and changed rows | text | for incremental reads | free text | none |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
| DatabaseConnectionSettings | connection_has_database_connection_settings_reverse | Connection | zero or one | one |
