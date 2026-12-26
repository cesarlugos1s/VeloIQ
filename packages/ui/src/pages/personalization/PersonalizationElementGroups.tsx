/** The console's centre: the groups of the chosen scope by module group, each listing its elements when open. */
import React, { useMemo, useState } from "react";
import { useInvalidate } from "@refinedev/core";
import { Alert, Button, Collapse, Empty, Space, Tag, Typography } from "antd";
import { EditOutlined, ExportOutlined, HistoryOutlined, PlusOutlined } from "@ant-design/icons";
import { PersonalizationHistoryModal, type HistoryTarget } from "./PersonalizationHistory";
import { useNavigate } from "react-router-dom";
import { DynamicList } from "../../components/DynamicResource";
import type { ModelDef, RowActionDef } from "../../components/DynamicResource/types";
import { labelOfModel, translate, type PersonalizationGroup, openInNewTab } from "./personalizationConsoleData";

const { Text, Title } = Typography;

interface GroupsProps {
    groups: PersonalizationGroup[];
    elementsModel: ModelDef;
    allModels: ModelDef[];
    openGroupKeys: string[];
    onOpenGroupKeysChange: (keys: string[]) => void;
}

/** The standard table of one group's elements in one scope. */
const PersonalizationElementList: React.FC<{
    listKey: string; elementsModel: ModelDef; allModels: ModelDef[];
}> = ({ listKey, elementsModel, allModels }) => {
    const navigate = useNavigate();
    const invalidate = useInvalidate();
    const [historyOf, setHistoryOf] = useState<HistoryTarget | null>(null);
    // The rows name each model by its class name; the column shows the name people know it by.
    // spec: explore-personalizations-by-model-module-and-application :: Models named as in the application
    const modelWithDisplayNames = useMemo<ModelDef>(() => ({
        ...elementsModel,
        fields: elementsModel.fields.map((field) => (field.key !== "models" ? field : {
            ...field,
            options: allModels.map((model) => ({ value: model.name, label: labelOfModel(model.name, allModels) })),
        })),
    }), [elementsModel, allModels]);
    // spec: add-personalizations-from-the-console :: Open and Edit
    const rowActions: RowActionDef[] = [
        {
            key: "open-personalization", label: "Open", icon: <ExportOutlined />,
            isVisible: (element) => Boolean(element.open_url),
            onExecute: async (element) => openInNewTab(element.open_url),
        },
        {
            key: "edit-personalization", label: "Edit", icon: <EditOutlined />,
            isVisible: (element) => Boolean(element.edit_url),
            onExecute: async (element) => openInNewTab(element.edit_url),
        },
        {
            key: "history-of-personalization", label: "History", icon: <HistoryOutlined />,
            isVisible: (element) => Boolean(element.has_history),
            onExecute: async (element) => setHistoryOf({
                element_type_key: element.element_type_key, element_key: element.element_key, name: element.name, listed: true,
            }),
        },
    ];
    // spec: explore-personalizations-by-model-module-and-application :: Standard table for each list
    return (
        <>
        <DynamicList
            key={listKey}
            model={modelWithDisplayNames}
            allModels={allModels}
            isEmbedded
            title=""
            listViewType="table"
            showCreate={false}
            showActions={false}
            filter={{ field: "type_scopes", operator: "eq", value: listKey }}
            rowActions={rowActions}
            // Clicking a row or its name opens the element, as its Open button does.
            onRowClick={(element) => { if (element.open_url) openInNewTab(element.open_url); }}
        />
        <PersonalizationHistoryModal target={historyOf} onClose={() => setHistoryOf(null)}
            onRestored={() => void invalidate({ resource: elementsModel.resource || elementsModel.name, invalidates: ["list"] })} />
        </>
    );
};

// spec: explore-personalizations-by-model-module-and-application :: Groups by module group and type
// spec: group-personalization-element-types-by-module-group :: Grouped by module group
export const PersonalizationElementGroups: React.FC<GroupsProps> = ({
    groups, elementsModel, allModels, openGroupKeys, onOpenGroupKeysChange,
}) => {
    const navigate = useNavigate();
    const moduleGroups = Array.from(new Set(groups.map((group) => group.module_group)));
    const listOf = (group: PersonalizationGroup, scope: string, count: number) => {
        if (!count) return <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} />;
        const listKey = `${group.element_type_key}|${scope}`;
        return <PersonalizationElementList listKey={listKey} elementsModel={elementsModel} allModels={allModels} />;
    };
    return (
        <>
            {moduleGroups.map((moduleGroup) => {
                const typesOfGroup = groups.filter((group) => group.module_group === moduleGroup);
                return (
                    <section key={moduleGroup} style={{ marginBottom: 6 }}>
                        <Title level={5} style={{ margin: "0 0 2px" }}>{typesOfGroup[0].module_group_label}</Title>
                        {/* Each type is its own card, in the page's color scheme, like the sections of the configuration consoles. */}
                        {
                            // spec: explore-personalizations-by-model-module-and-application :: Group cards in the color scheme
                        }
                        {typesOfGroup.map((group) => (
                            // The id is where the map scrolls to.
                            <div key={group.element_type_key} id={`personalization-type-${group.element_type_key}`}>
                            <Collapse
                                className="jm-panel-box"
                                style={{ marginBottom: 6 }}
                                size="small"
                                destroyOnHidden
                                activeKey={openGroupKeys.includes(group.element_type_key) ? [group.element_type_key] : []}
                                onChange={(keys) => {
                                    const isOpen = (Array.isArray(keys) ? keys : [keys]).length > 0;
                                    const otherKeys = openGroupKeys.filter((key) => key !== group.element_type_key);
                                    onOpenGroupKeysChange(isOpen ? [...otherKeys, group.element_type_key] : otherKeys);
                                }}
                                items={[{
                                key: group.element_type_key,
                                classNames: { header: "jm-panel-header" },
                                label: (
                                    <Space size={6}>
                                        <Text strong className="jm-panel-title">{group.label}</Text>
                                        <Tag>{group.lists.reduce((total, list) => total + list.count, 0)}</Tag>
                                    </Space>
                                ),
                                // spec: add-personalizations-from-the-console :: Add button on each group
                                extra: group.add_url ? (
                                    <Button size="small" icon={<PlusOutlined />} onClick={(event) => {
                                        // The button neither opens nor folds its group.
                                        event.stopPropagation();
                                        navigate(group.add_url as string);
                                    }}>
                                        {translate("Add")}
                                    </Button>
                                ) : null,
                                children: group.could_not_be_listed ? (
                                    <Alert type="error" showIcon message={translate("These personalizations could not be listed.")} />
                                ) : (
                                    <>
                                        {
                                            // spec: explore-personalizations-by-model-module-and-application :: No empty state above the lists of the models
                                        }
                                        {(group.lists[0].count > 0 || !group.lists[1]?.count)
                                            && listOf(group, group.lists[0].scope, group.lists[0].count)}
                                        {group.lists[1] && group.lists[1].count > 0 && (
                                            <>
                                                <Text type="secondary">{translate("In its models")}</Text>
                                                {listOf(group, group.lists[1].scope, group.lists[1].count)}
                                            </>
                                        )}
                                    </>
                                ),
                                }]}
                            />
                            </div>
                        ))}
                    </section>
                );
            })}
        </>
    );
};
