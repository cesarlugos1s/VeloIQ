/**
 * Describe what you want: a sentence becomes a plan of elements, each drafted into its own page.
 *
 * The console stores no element: saving a draft in its page is the approval. A plan that is only
 * partly saved is shown until its administrator continues it, keeps it or rolls it back.
 */
import React, { useEffect, useRef, useState } from "react";
import { Alert, Button, Card, Input, List, message, Modal, notification, Space, Tag, Typography } from "antd";
import { httpClient } from "../../providers/httpClient";
import { translate } from "./personalizationConsoleData";
import {
    usePersonalizationPlans, type PersonalizationPlan, type PersonalizationPlanItem,
    type PersonalizationRollBackElement,
} from "./personalizationPlanData";

const { Text } = Typography;

const errorText = (error: any): string =>
    error?.response?.data?.detail ?? translate("The request could not be completed.");

const stateLabel = (item: PersonalizationPlanItem): string => {
    if (item.state === "saved") return translate("Saved");
    if (item.state === "removed") return translate("Removed");
    if (item.problems.length) return translate("Needs correction");
    if (item.waiting) return translate("Waiting");
    return item.state === "drafted" ? translate("Draft ready") : translate("Proposed");
};

const RollBackList: React.FC<{ elements: PersonalizationRollBackElement[]; done?: boolean }> = ({ elements, done }) => (
    <ul style={{ margin: 0, paddingLeft: 18 }}>
        {elements.map((element) => (
            <li key={element.title}>
                {element.title}: {element.reason
                    ? `${translate("Left")} — ${element.reason}`
                    : translate(done ? "Deleted" : "Will be deleted")}
            </li>
        ))}
    </ul>
);

// spec: describe-a-personalization-in-the-personalization-console :: Sentence box in the Personalization Console
export const DescribeWhatYouWantPanel: React.FC<{
    modelName: string | null;
    moduleName: string | null;
    /** Called after elements were deleted, so the console's lists are read again. */
    onElementsChanged: () => void;
}> = ({ modelName, moduleName, onElementsChanged }) => {
    const { available, plans, reload, plansUrl, loadingFailed } = usePersonalizationPlans();
    const [sentence, setSentence] = useState("");
    const [busy, setBusy] = useState(false);
    const [editedItem, setEditedItem] = useState<{ id: number; instruction: string } | null>(null);
    const plan: PersonalizationPlan | undefined = plans[0];
    const incompletePlans = plans.filter((candidate) => candidate.incomplete);

    useEffect(() => { if (plan) setSentence(plan.sentence); }, [plan?.id]);

    // spec: describe-a-personalization-in-the-personalization-console :: Incomplete plans are made known
    const incompleteRef = useRef<PersonalizationPlan[]>([]);
    incompleteRef.current = incompletePlans;
    useEffect(() => () => {
        incompleteRef.current.forEach((left) => notification.warning({
            key: `personalization-plan-${left.id}`,
            duration: 0,
            message: `${translate("Incomplete plan")} (${left.saved_count}/${left.total_count})`,
            description: `${left.sentence} — ${translate("Open the Personalization Console to continue, keep or roll back the plan.")}`,
        }));
    }, []);

    const run = async (action: () => Promise<unknown>) => {
        setBusy(true);
        try {
            await action();
            await reload();
        } catch (error) {
            message.error(errorText(error));
            await reload();
        } finally {
            setBusy(false);
        }
    };

    // spec: describe-a-personalization-in-the-personalization-console :: Asking for a new plan
    const propose = () => {
        const send = () => run(() => httpClient.post(plansUrl, {
            sentence, model_name: modelName, module_name: moduleName, replaced_plan_id: plan?.id ?? null,
        }));
        if (plan?.was_changed) {
            Modal.confirm({
                title: translate("The changes made to the plan are lost."), cancelText: translate("Cancel"), onOk: send,
            });
        } else void send();
    };

    // The tab is opened on the click itself, or the browser blocks it.
    const openDraft = (item: PersonalizationPlanItem) => {
        const tab = window.open("", "_blank");
        void run(async () => {
            try {
                const response = await httpClient.post(`${plansUrl}/items/${item.id}/draft`);
                if (tab) tab.location.href = response.data.url;
            } catch (error) {
                tab?.close();
                throw error;
            }
        });
    };

    // spec: describe-a-personalization-in-the-personalization-console :: Discarding a plan
    const discard = (discarded: PersonalizationPlan) => Modal.confirm({
        title: translate("Discard this plan?"),
        content: translate("Nothing was saved from it, so nothing else changes."),
        okText: translate("Discard plan"),
        cancelText: translate("Cancel"),
        okButtonProps: { danger: true },
        // The request stays in the box, to be changed and proposed again.
        onOk: () => run(() => httpClient.delete(`${plansUrl}/${discarded.id}`)),
    });

    const rollBack = async (rolledBack: PersonalizationPlan) => {
        const address = `${plansUrl}/${rolledBack.id}/roll-back`;
        const preview = await httpClient.get(address);
        Modal.confirm({
            title: translate("Roll back this plan?"),
            content: <RollBackList elements={preview.data.elements} />,
            okText: translate("Roll back"),
            cancelText: translate("Cancel"),
            okButtonProps: { danger: true },
            onOk: () => run(async () => {
                const response = await httpClient.post(address);
                setSentence(response.data.sentence);
                if (response.data.elements.some((element: PersonalizationRollBackElement) => !element.deleted)) {
                    Modal.info({
                        title: translate("Some elements were left."),
                        content: <RollBackList elements={response.data.elements} done />,
                    });
                }
                onElementsChanged();
            }),
        });
    };

    if (loadingFailed && available === null) {
        return <Alert type="error" showIcon style={{ marginBottom: 6 }}
            message={translate("The box to describe a personalization could not be loaded.")} />;
    }
    if (available === null) return null;

    return (
        <Card size="small" title={<span className="jm-panel-title">{translate("Describe the personalization to create")}</span>}
            style={{ marginBottom: 6 }} styles={{ header: { minHeight: 28, padding: "0 8px" }, body: { padding: "4px 8px" } }}>
            {!available && <Alert type="info" showIcon message={translate("A language model is required.")} />}
            <Space.Compact style={{ width: "100%" }}>
                <Input.TextArea autoSize={{ minRows: 1, maxRows: 4 }} value={sentence} disabled={!available}
                    onChange={(event) => setSentence(event.target.value)} />
                <Button type="primary" loading={busy} disabled={!available || !sentence.trim()} onClick={propose}>
                    {plan ? translate("Propose again") : translate("Propose")}
                </Button>
            </Space.Compact>

            {plan && (
                <>
                    {plan.incomplete && (
                        <Alert type="warning" showIcon style={{ marginTop: 6 }}
                            message={`${translate("Incomplete plan")} (${plan.saved_count}/${plan.total_count})`}
                            description={plan.without_effect.map((pair) => (
                                <div key={`${pair.saved}-${pair.missing}`}>
                                    {pair.saved}: {translate("has no effect from this plan without")} {pair.missing}
                                </div>
                            ))}
                            action={(
                                <Space size={4} wrap>
                                    <Button size="small" type="primary"
                                        onClick={() => {
                                            const next = plan.items.find((item) =>
                                                item.state !== "saved" && item.state !== "removed"
                                                && !item.waiting && !item.problems.length);
                                            if (next) openDraft(next);
                                        }}>
                                        {translate("Continue")}
                                    </Button>
                                    <Button size="small" onClick={() => run(() => httpClient.post(`${plansUrl}/${plan.id}/keep`))}>
                                        {translate("Keep as it is")}
                                    </Button>
                                    <Button size="small" danger onClick={() => void rollBack(plan)}>
                                        {translate("Roll back")}
                                    </Button>
                                </Space>
                            )} />
                    )}
                    {plan.nothing_fits_reason && !plan.items.length && (
                        <Alert type="info" showIcon style={{ marginTop: 6 }} message={plan.nothing_fits_reason} />
                    )}
                    {plan.missing_types.length > 0 && (
                        <Alert type="info" showIcon style={{ marginTop: 6 }}
                            message={`${translate("Needed but cannot be drafted yet:")} ${plan.missing_types.join(", ")}`} />
                    )}
                    {/* The plan's items are steps with their own controls, not rows of a table. */}
                    <List size="small" dataSource={plan.items} locale={{ emptyText: translate("Nothing was proposed.") }}
                        renderItem={(item) => (
                            <List.Item
                                actions={item.state === "saved" || item.state === "removed" ? [] : [
                                    <Button key="edit" size="small" type="link"
                                        onClick={() => setEditedItem({ id: item.id, instruction: item.instruction })}>
                                        {translate("Edit")}
                                    </Button>,
                                    <Button key="remove" size="small" type="link" danger
                                        onClick={() => run(() => httpClient.patch(`${plansUrl}/items/${item.id}`, { remove: true }))}>
                                        {translate("Remove")}
                                    </Button>,
                                    ...(plan.state === "accepted" ? [
                                        <Button key="draft" size="small" loading={busy}
                                            disabled={item.waiting || item.problems.length > 0} onClick={() => openDraft(item)}>
                                            {translate("Open draft")}
                                        </Button>,
                                    ] : []),
                                ]}>
                                <div style={{ flex: 1, minWidth: 0 }}>
                                    <Space size={6} wrap>
                                        <Text strong>{item.number}.</Text>
                                        <Tag>{item.element_type_label}</Tag>
                                        <Text delete={item.state === "removed"}>{item.title}</Text>
                                        <Tag>{stateLabel(item)}</Tag>
                                        {item.needs.length > 0 && (
                                            <Text type="secondary">{translate("Needs")} {item.needs.join(", ")}</Text>
                                        )}
                                    </Space>
                                    {editedItem?.id === item.id ? (
                                        <Space.Compact style={{ width: "100%" }}>
                                            <Input.TextArea autoSize value={editedItem.instruction}
                                                onChange={(event) => setEditedItem({ id: item.id, instruction: event.target.value })} />
                                            <Button onClick={() => {
                                                const { instruction } = editedItem;
                                                setEditedItem(null);
                                                void run(() => httpClient.patch(`${plansUrl}/items/${item.id}`, { instruction }));
                                            }}>
                                                {translate("Save")}
                                            </Button>
                                        </Space.Compact>
                                    ) : <div><Text type="secondary">{item.instruction}</Text></div>}
                                    {item.problems.length > 0 && (
                                        <Text type="danger">{translate("Unknown or missing:")} {item.problems.join(", ")}</Text>
                                    )}
                                </div>
                            </List.Item>
                        )} />
                    <Space size={4} wrap>
                        {plan.state === "proposed" && plan.items.length > 0 && (
                            <Button size="small" type="primary" loading={busy}
                                onClick={() => run(() => httpClient.post(`${plansUrl}/${plan.id}/accept`))}>
                                {translate("Accept plan")}
                            </Button>
                        )}
                        {plan.saved_count === 0 && (
                            <Button size="small" danger disabled={busy} onClick={() => discard(plan)}>
                                {translate("Discard plan")}
                            </Button>
                        )}
                    </Space>
                </>
            )}
        </Card>
    );
};
