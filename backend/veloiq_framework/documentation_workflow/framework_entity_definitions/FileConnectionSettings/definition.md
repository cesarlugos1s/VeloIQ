## Fields

| Field | Description | Type | Required | Allowed values | Default |
| --- | --- | --- | --- | --- | --- |
| location | Where the files are | choice | yes | local_folder, sftp_folder | local_folder |
| folder_path | Folder that holds the files | text | yes | free text | none |
| file_pattern | Which files are used | text | yes | a file name pattern | * |
| format | File format | choice | yes | csv, excel, json | csv |
| encoding | Text encoding | text | no | a character set name | utf-8 |
| delimiter | Separator of a CSV file | text | for CSV | one character | , |
| has_header | First row holds column names | yes or no | for CSV and Excel | true, false | true |
| host | SFTP server | text | for SFTP | a host name | none |
| port | SFTP port | number | for SFTP | 1 to 65535 | 22 |
| username | SFTP user | text | for SFTP | free text | none |
| host_key_fingerprint | Expected fingerprint of the SFTP server | text | for SFTP | free text | none |

## Relations

Subject cardinality: how many subjects are linked to one object. Object cardinality: how many objects are linked to one subject.

| Subject entity | Relation | Object entity | Subject cardinality | Object cardinality |
| --- | --- | --- | --- | --- |
| FileConnectionSettings | connection_has_file_connection_settings_reverse | Connection | zero or one | one |
