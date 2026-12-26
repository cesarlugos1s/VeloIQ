/**
 * History of personalizations: the revisions of one element, compared with what it is now and restored
 * after confirmation, and the list of the changed and deleted elements of the console's scope.
 * Administrators only; the backend enforces it.
 */
import React, { useEffect, useState } from "react";
import { Alert, Button, Collapse, Empty, List, Modal, Popconfirm, Space, Tag, Typography, message } from "antd";
import { useApiUrl } from "@refinedev/core";
import { httpClient } from "../../providers/httpClient";
import { translate } from "./personalizationConsoleData";

const { Text } = Typography;

export interface HistoryTarget {
    element_type_key: string;
    element_key: string;
    name: string;
    /** True when element_key is the console's key of a listed element, not the history's own. */
    listed: boolean;
}

interface Revision {
    id: number; operation: string; user_name: string; created_at: string; drafted: boolean;
    definition: Record<string, unknown>;
}

const OPERATION_LABELS: Record<string, string> = {
    existing: "Existing", created: "Created", changed: "Modified", deleted: "Deleted", restored: "Restored",
};

const useHistoryUrl = () => `${useApiUrl()}/veloiq/personalization-history`;
const failureText = (error: any) => error?.response?.data?.detail ?? translate("Save failed");
const shown = (value: unknown) => (value === undefined ? "—" : typeof value === "string" ? value : JSON.stringify(value, null, 2));
/** The server writes UTC times without a zone. */
const localTime = (time: string) => new Date(/[Z+]/.test(time) ? time : `${time}Z`).toLocaleString();

/** The properties in which a revision differs from the current definition, side by side. */
const Differences: React.FC<{ revision: Record<string, unknown>; current: Record<string, unknown> | null }> = ({ revision, current }) => {
    const names = Array.from(new Set([...Object.keys(revision), ...Object.keys(current ?? {})]))
        .filter((name) => JSON.stringify(revision[name]) !== JSON.stringify(current?.[name]));
    if (!names.length) return <Text type="secondary">{translate("Same as current.")}</Text>;
    const cell: React.CSSProperties = { whiteSpace: "pre-wrap", wordBreak: "break-word", maxHeight: 200, overflow: "auto", margin: 0 };
    return (
        <div style={{ display: "grid", gridTemplateColumns: "minmax(90px, auto) 1fr 1fr", gap: 8 }}>
            <Text strong>{translate("Property")}</Text>
            <Text strong>{translate("This revision")}</Text>
            <Text strong>{translate("Current")}</Text>
            {names.map((name) => (
                <React.Fragment key={name}>
                    <Text>{name}</Text>
                    <pre style={cell}>{shown(revision[name])}</pre>
                    <pre style={cell}>{shown(current?.[name])}</pre>
                </React.Fragment>
            ))}
        </div>
    );
};

// spec: keep-history-and-roll-back-personalizations-in-the-personalization-console :: History in the Personalization Console
// spec: keep-history-and-roll-back-personalizations-in-the-personalization-console :: Restore a revision
export const PersonalizationHistoryModal: React.FC<{
    target: HistoryTarget | null; onClose: () => void; onRestored?: () => void;
}> = ({ target, onClose, onRestored }) => {
    const url = useHistoryUrl();
    const [history, setHistory] = useState<{ current: Record<string, unknown> | null; revisions: Revision[] } | null>(null);
    const [problem, setProblem] = useState("");

    const load = async () => {
        if (!target) return;
        try {
            const { data } = await httpClient.get(`${url}/revisions`, {
                params: { element_type_key: target.element_type_key, element_key: target.element_key, listed: target.listed },
            });
            setHistory(data);
        } catch (error) { setProblem(failureText(error)); }
    };
    useEffect(() => { setHistory(null); setProblem(""); void load(); }, [target?.element_type_key, target?.element_key]);

    const restore = async (revisionId: number) => {
        setProblem("");
        try {
            await httpClient.post(`${url}/revisions/${revisionId}/restore`);
            message.success(translate("Restored"));
            await load();
            onRestored?.();
        } catch (error) { setProblem(failureText(error)); }
    };

    return (
        <Modal open={Boolean(target)} onCancel={onClose} footer={null} width={900}
            title={`${translate("History")} • ${target?.name ?? ""}`}>
            {problem && <Alert type="error" showIcon message={problem} style={{ marginBottom: 6 }} />}
            {history && !history.revisions.length && <Empty description={translate("No history yet.")} />}
            {history && history.revisions.length > 0 && (
                <Collapse size="small" items={history.revisions.map((revision) => ({
                    key: String(revision.id),
                    label: (
                        <Space size={6} wrap>
                            <Text>{localTime(revision.created_at)}</Text>
                            <Tag>{translate(OPERATION_LABELS[revision.operation])}</Tag>
                            <Text type="secondary">{revision.user_name}</Text>
                            {revision.drafted && <Tag color="blue">{translate("Drafted by a language model")}</Tag>}
                        </Space>
                    ),
                    extra: (
                        <span onClick={(event) => event.stopPropagation()}>
                            <Popconfirm title={translate("Restore this revision?")} onConfirm={() => restore(revision.id)}>
                                <Button size="small">{translate("Restore")}</Button>
                            </Popconfirm>
                        </span>
                    ),
                    children: <Differences revision={revision.definition} current={history.current} />,
                }))} />
            )}
        </Modal>
    );
};

// spec: keep-history-and-roll-back-personalizations-in-the-personalization-console :: History in the Personalization Console
export const PersonalizationHistoryPanel: React.FC<{
    modelName: string | null; moduleName: string | null; onRestored: () => void;
}> = ({ modelName, moduleName, onRestored }) => {
    const url = useHistoryUrl();
    const [elements, setElements] = useState<any[] | null>(null);
    const [target, setTarget] = useState<HistoryTarget | null>(null);

    const load = async () => {
        const params = modelName ? { model: modelName } : moduleName ? { module: moduleName } : {};
        try {
            setElements((await httpClient.get(url, { params })).data);
        } catch (error) { message.error(failureText(error)); }
    };

    return (
        <>
            <Collapse size="small" className="jm-panel-box" style={{ marginBottom: 6 }}
                onChange={(keys) => { if (keys.length) void load(); }}
                items={[{
                    key: "history", classNames: { header: "jm-panel-header" },
                    label: <span className="jm-panel-title">{translate("Changed and deleted elements")}</span>,
                    children: (
                        <List size="small" dataSource={elements ?? []} loading={elements === null}
                            pagination={{ pageSize: 10, hideOnSinglePage: true }}
                            locale={{ emptyText: translate("No history yet.") }}
                            renderItem={(element: any) => (
                                <List.Item actions={[
                                    <Button key="history" size="small" onClick={() => setTarget({ ...element, listed: false })}>
                                        {translate("History")}
                                    </Button>,
                                ]}>
                                    <Space size={6} wrap>
                                        <Tag>{element.type_label}</Tag>
                                        <Text>{element.name}</Text>
                                        <Text type="secondary">{localTime(element.changed_at)}</Text>
                                        {element.deleted && <Tag color="red">{translate("Deleted element")}</Tag>}
                                    </Space>
                                </List.Item>
                            )} />
                    ),
                }]} />
            <PersonalizationHistoryModal target={target} onClose={() => setTarget(null)}
                onRestored={() => { void load(); onRestored(); }} />
        </>
    );
};
