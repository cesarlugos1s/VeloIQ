/**
 * Personalization Console: one place to explore the no-code personalizations of an application and
 * to start new ones. It only lists and navigates; each personalization is created, changed and
 * deleted in the configuration page of its type.
 *
 * The view, the chosen model or module and the opened group are in the URL, so links can point to them.
 */
import React, { useEffect, useState } from "react";
import { Alert, Button, Space, Spin, Tabs, Tag, theme, Typography } from "antd";
import { SettingOutlined } from "@ant-design/icons";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useAllModelsIncludingNonModelData } from "../../contexts/AllModelsContext";
import { CollapsibleSidePanel, TonedPage, useRememberedFlag } from "../../components/PageStyling";
import { PersonalizationCoverageView } from "./PersonalizationCoverageView";
import { PersonalizationElementGroups } from "./PersonalizationElementGroups";
import { PersonalizationMapView } from "./PersonalizationMapView";
import { PersonalizationScopePanel } from "./PersonalizationScopePanel";
import {
    labelOfModel, PERSONALIZATION_COVERAGE_RESOURCE_NAME, PERSONALIZATION_ELEMENTS_RESOURCE_NAME,
    translate, usePersonalizationScope, type PersonalizationScopeChoice,
} from "./personalizationConsoleData";

const { Title } = Typography;

// spec: personalization-console :: Personalization Console page
// spec: personalization-console :: No own change of personalizations
export const PersonalizationConsolePage: React.FC = () => {
    const { token } = theme.useToken();
    const navigate = useNavigate();
    const allModels = useAllModelsIncludingNonModelData();
    const [searchParams, setSearchParams] = useSearchParams();
    const view = searchParams.get("view") ?? "explore";
    const choice: PersonalizationScopeChoice = { model: searchParams.get("model"), module: searchParams.get("module") };
    const linkedGroup = searchParams.get("group");

    // Every load of the page starts with all groups folded: an open group costs a request for its list.
    // spec: explore-personalizations-by-model-module-and-application :: Groups by lane and type
    const [openGroupKeys, setOpenGroupKeys] = useState<string[]>([]);
    const [scopePanelCollapsed, setScopePanelCollapsed] = useRememberedFlag("personalizationConsole.scopePanelCollapsed");

    useEffect(() => {
        if (linkedGroup && !openGroupKeys.includes(linkedGroup)) setOpenGroupKeys([...openGroupKeys, linkedGroup]);
    }, [linkedGroup]);

    const show = (nextView: string, nextChoice: PersonalizationScopeChoice, group?: string) => {
        const next: Record<string, string> = { view: nextView };
        if (nextChoice.model) next.model = nextChoice.model;
        if (nextChoice.module) next.module = nextChoice.module;
        if (group) next.group = group;
        setSearchParams(next);
    };

    const { content, failed } = usePersonalizationScope(choice);
    // Coverage adds from the whole application's knowledge of what the user may add.
    const { content: applicationContent } = usePersonalizationScope({ model: null, module: null });
    const elementsModel = allModels.find((model) => model.resource === PERSONALIZATION_ELEMENTS_RESOURCE_NAME);
    const coverageModel = allModels.find((model) => model.resource === PERSONALIZATION_COVERAGE_RESOURCE_NAME);

    if (failed) return <Alert type="error" showIcon message={translate("The Personalization Console could not be loaded.")} />;
    // The definitions of the two lists are loaded from the back end after sign-in.
    if (!content || !elementsModel || !coverageModel) return <Spin />;

    const chosenModule = content.modules.find((module) => module.key === choice.module);
    const scopeTitle = choice.model ? labelOfModel(choice.model, allModels)
        : chosenModule?.label ?? translate("Whole application");
    // spec: explore-personalizations-by-model-module-and-application :: Protection badges
    const badges = content.badges.filter((badge) => badge.model === choice.model);
    const isWholeApplication = !choice.model && !choice.module;

    const scopePanel = (
        <CollapsibleSidePanel title={translate("Models and modules")} side="left" token={token} width={240}
            resizable widthStorageKey="personalizationConsole.scopePanelWidth"
            collapsed={scopePanelCollapsed} onCollapsedChange={setScopePanelCollapsed}>
            <PersonalizationScopePanel modules={content.modules} allModels={allModels} choice={choice}
                onChoose={(nextChoice) => show(view === "coverage" ? "explore" : view, nextChoice)} />
        </CollapsibleSidePanel>
    );

    const explore = (
        <div style={{ display: "flex", alignItems: "stretch", height: "calc(100vh - 160px)" }}>
            {scopePanel}
            <main style={{ flex: 1, minWidth: 0, overflow: "auto", padding: "0 8px" }}>
                <Space size={6} wrap style={{ marginBottom: 6 }}>
                    <Title level={4} style={{ margin: 0 }}>{scopeTitle}</Title>
                    {badges.map((badge) => <Tag key={badge.label}>{badge.label}</Tag>)}
                    {isWholeApplication && content.is_administrator && (
                        // spec: register-veloiq-personalization-element-types :: Platform settings
                        <Button size="small" icon={<SettingOutlined />} onClick={() => navigate("/system-config")}>
                            {translate("System Configuration")}
                        </Button>
                    )}
                </Space>
                <PersonalizationElementGroups groups={content.groups} elementsModel={elementsModel} allModels={allModels}
                    openGroupKeys={openGroupKeys} onOpenGroupKeysChange={setOpenGroupKeys} />
                {content.needs_attention_groups.length > 0 && (
                    <>
                        <Title level={5} style={{ margin: "6px 0 2px" }}>{translate("Needs attention")}</Title>
                        <PersonalizationElementGroups groups={content.needs_attention_groups} elementsModel={elementsModel}
                            allModels={allModels} openGroupKeys={openGroupKeys} onOpenGroupKeysChange={setOpenGroupKeys} />
                    </>
                )}
            </main>
        </div>
    );

    return (
        <TonedPage seed="module:personalization_console">
            <div style={{ padding: "0 8px 8px" }}>
                <Title level={3} style={{ margin: "0 0 2px" }}>{translate("Personalization Console")}</Title>
                <Tabs
                    size="small"
                    destroyOnHidden
                    activeKey={view}
                    onChange={(nextView) => show(nextView, choice)}
                    items={[
                        { key: "explore", label: translate("Explore"), children: explore },
                        {
                            key: "coverage", label: translate("Coverage"),
                            children: (
                                <PersonalizationCoverageView coverageModel={coverageModel} allModels={allModels}
                                    groups={applicationContent?.groups ?? []}
                                    onOpenElements={(model, elementTypeKey) => show("explore", { model, module: null }, elementTypeKey)} />
                            ),
                        },
                        {
                            key: "map", label: translate("Map"),
                            children: (
                                <div style={{ display: "flex", alignItems: "stretch", height: "calc(100vh - 160px)" }}>
                                    {scopePanel}
                                    <div style={{ flex: 1, minWidth: 0, overflow: "auto" }}>
                                        <PersonalizationMapView choice={choice} title={scopeTitle} />
                                    </div>
                                </div>
                            ),
                        },
                    ]}
                />
            </div>
        </TonedPage>
    );
};
