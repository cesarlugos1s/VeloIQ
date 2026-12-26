/**
 * Move personalizations between environments: export chosen elements of the
 * console's scope into one file, or preview and import such a file.
 * Administrators only; the backend enforces it.
 */
import React, { useState } from "react";
import { Alert, Button, Card, Collapse, Space, Table, Tag, message } from "antd";
import { useApiUrl } from "@refinedev/core";
import { httpClient } from "../../providers/httpClient";
import { translateText as translate } from "../../components/DynamicResource/utils/i18n";

interface ExportableElement { element_type_key: string; type_label: string; element_key: string; name: string; }
interface PreviewRow { index: number; name: string; type_label: string; status: string; reason: string; imported?: boolean; }

const STATUS_COLORS: Record<string, string> = { add: "green", change: "orange", unchanged: "default", refused: "red" };
const STATUS_LABELS: Record<string, string> = { add: "Added", change: "Changed", unchanged: "Unchanged", refused: "Refused" };

const rowKey = (element: ExportableElement) => `${element.element_type_key}/${element.element_key}`;
const failureText = (error: any) => error?.response?.data?.detail ?? translate("Save failed");

// spec: move-personalizations-between-environments-in-the-personalization-console :: Export from the Personalization Console
// spec: move-personalizations-between-environments-in-the-personalization-console :: Preview before import
export const PersonalizationTransferPanel: React.FC<{ modelName: string | null; moduleName: string | null }> = ({ modelName, moduleName }) => {
    const url = `${useApiUrl()}/veloiq/personalization-transfer`;
    const [elements, setElements] = useState<ExportableElement[] | null>(null);
    const [notExportable, setNotExportable] = useState<string[]>([]);
    const [chosen, setChosen] = useState<React.Key[]>([]);
    const [file, setFile] = useState<unknown>(null);
    const [preview, setPreview] = useState<PreviewRow[] | null>(null);
    const [selected, setSelected] = useState<React.Key[]>([]);

    const listElements = async () => {
        const params = modelName ? { model: modelName } : moduleName ? { module: moduleName } : {};
        try {
            const { data } = await httpClient.get(`${url}/exportable`, { params });
            setElements(data.elements);
            setNotExportable(data.not_exportable);
            setChosen(data.elements.map(rowKey));
        } catch (error) { message.error(failureText(error)); }
    };

    const download = async () => {
        try {
            const { data } = await httpClient.post(`${url}/export`, {
                elements: (elements ?? []).filter((element) => chosen.includes(rowKey(element))),
            });
            if (data.not_exported.length) message.warning(`${translate("Not exported")}: ${data.not_exported.join(", ")}`);
            const address = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
            const link = document.createElement("a");
            link.href = address;
            link.download = `personalizations-${modelName ?? moduleName ?? "application"}.json`;
            link.click();
            URL.revokeObjectURL(address);
        } catch (error) { message.error(failureText(error)); }
    };

    const readFile = async (picked?: File) => {
        if (!picked) return;
        try {
            const content = JSON.parse(await picked.text());
            const { data } = await httpClient.post(`${url}/preview`, { file: content });
            setFile(content);
            setPreview(data);
            // Only what is new is preselected: overwriting is chosen by hand.
            setSelected((data as PreviewRow[]).filter((row) => row.status === "add").map((row) => row.index));
        } catch (error) { message.error(failureText(error)); }
    };

    const importSelected = async () => {
        try {
            const { data } = await httpClient.post(`${url}/import`, { file, selected });
            setPreview(data);
            setSelected([]);
            setFile(null);
        } catch (error) { message.error(failureText(error)); }
    };

    const columns = [{ title: translate("Type"), dataIndex: "type_label" }, { title: translate("Name"), dataIndex: "name" }];

    return (
        <Collapse size="small" style={{ marginBottom: 6 }} items={[{
            key: "transfer",
            label: <span className="jm-panel-title">{translate("Move between environments")}</span>,
            children: (
                <Space direction="vertical" size={6} style={{ width: "100%" }}>
                    <Card size="small" title={translate("Export")} styles={{ header: { minHeight: 28, padding: "0 8px" }, body: { padding: "4px 8px" } }}>
                        <Space size={6}>
                            <Button size="small" onClick={listElements}>{translate("Choose elements")}</Button>
                            <Button size="small" type="primary" disabled={!chosen.length} onClick={download}>{translate("Export")}</Button>
                        </Space>
                        {notExportable.length > 0 && (
                            <Alert type="info" showIcon style={{ marginTop: 6 }} message={`${translate("Not exported")}: ${notExportable.join(", ")}`} />
                        )}
                        {elements && (
                            <Table size="small" rowKey={rowKey} dataSource={elements} columns={columns} pagination={{ pageSize: 10 }}
                                rowSelection={{ selectedRowKeys: chosen, onChange: setChosen, preserveSelectedRowKeys: true }} />
                        )}
                    </Card>
                    <Card size="small" title={translate("Import")} styles={{ header: { minHeight: 28, padding: "0 8px" }, body: { padding: "4px 8px" } }}>
                        <Space size={6}>
                            <input type="file" accept="application/json,.json" onChange={(event) => { void readFile(event.target.files?.[0]); event.target.value = ""; }} />
                            <Button size="small" type="primary" disabled={!file || !selected.length} onClick={importSelected}>{translate("Import")}</Button>
                        </Space>
                        {preview && (
                            <Table size="small" rowKey="index" dataSource={preview} pagination={{ pageSize: 10 }}
                                columns={[...columns, {
                                    title: translate("Result"), render: (_value: unknown, row: PreviewRow) => (
                                        <Tag color={row.imported === false ? "red" : STATUS_COLORS[row.status]}>
                                            {row.imported === true ? translate("Imported") : row.imported === false ? row.reason
                                                : `${translate(STATUS_LABELS[row.status])}${row.reason ? `: ${row.reason}` : ""}`}
                                        </Tag>
                                    ),
                                }]}
                                rowSelection={file ? {
                                    selectedRowKeys: selected, onChange: setSelected, preserveSelectedRowKeys: true,
                                    getCheckboxProps: (row: PreviewRow) => ({ disabled: row.status !== "add" && row.status !== "change" }),
                                } : undefined} />
                        )}
                    </Card>
                </Space>
            ),
        }]} />
    );
};
