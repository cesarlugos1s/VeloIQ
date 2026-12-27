/**
 * Personalization Console: one place to explore the no-code personalizations of an application and
 * to start new ones. It only lists and navigates; each personalization is created, changed and
 * deleted in the configuration page of its type.
 *
 * The view, the chosen model or module and the opened group are in the URL, so links can point to them.
 */
import React, { useEffect, useState } from "react";
import { Alert, Button, Collapse, Space, Spin, Tabs, Tag, theme, Typography } from "antd";
import { SettingOutlined } from "@ant-design/icons";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useAllModelsIncludingNonModelData } from "../../contexts/AllModelsContext";
import { CollapsibleSidePanel, TonedPage, useRememberedFlag } from "../../components/PageStyling";
import { AskAboutPersonalizations } from "./AskAboutPersonalizations";
import { DescribeWhatYouWantPanel } from "./DescribeWhatYouWantPanel";
import { PersonalizationHistoryPanel } from "./PersonalizationHistory";
import { PersonalizationTransferPanel } from "./PersonalizationTransferPanel";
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

    // spec: map-personalizations-of-a-model-or-module :: Map section of the Explore view
    const [mapOpen, setMapOpen] = useRememberedFlag("personalizationConsole.mapOpen");
    // A link to the former Map view opens the section that replaced it.
    useEffect(() => { if (view === "map") setMapOpen(true); }, [view]);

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

    const { content, failed, reload } = usePersonalizationScope(choice);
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

    /** Opens the list of an element type clicked on the map and brings it into view. */
    const openListOfType = (elementTypeKey: string) => {
        setOpenGroupKeys((current) => (current.includes(elementTypeKey) ? current : [...current, elementTypeKey]));
        window.requestAnimationFrame(() => document.getElementById(`personalization-type-${elementTypeKey}`)
            ?.scrollIntoView({ behavior: "smooth", block: "start" }));
    };

    const scopePanel = (
        <CollapsibleSidePanel title={translate("Models and modules")} side="left" token={token} width={240}
            resizable widthStorageKey="personalizationConsole.scopePanelWidth"
            collapsed={scopePanelCollapsed} onCollapsedChange={setScopePanelCollapsed}>
            <PersonalizationScopePanel modules={content.modules} allModels={allModels} choice={choice}
                onChoose={(nextChoice) => show("explore", nextChoice)} />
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
                {content.can_ask_questions && (
                    <AskAboutPersonalizations key={`question/${choice.model}|${choice.module}`} choice={choice} />
                )}
                {content.is_administrator && (
                    <PersonalizationTransferPanel key={`${choice.model ?? ""}/${chosenModule?.name ?? ""}`}
                        modelName={choice.model ?? null} moduleName={chosenModule?.name ?? null} />
                )}
                {content.is_administrator && (
                    <PersonalizationHistoryPanel key={`history/${choice.model ?? ""}/${choice.module ?? ""}`}
                        modelName={choice.model ?? null} moduleName={choice.module ?? null}
                        onRestored={() => void reload()} />
                )}
                {content.is_administrator && (
                    <DescribeWhatYouWantPanel modelName={choice.model} moduleName={chosenModule?.name ?? null}
                        onElementsChanged={() => void reload()} />
                )}
                {!isWholeApplication && (
                    <Collapse size="small" className="jm-panel-box" style={{ marginBottom: 6 }} destroyOnHidden
                        activeKey={mapOpen ? ["map"] : []}
                        onChange={(keys) => setMapOpen((Array.isArray(keys) ? keys : [keys]).length > 0)}
                        items={[{
                            key: "map", classNames: { header: "jm-panel-header" },
                            label: <span className="jm-panel-title">{translate("Map")}</span>,
                            children: <PersonalizationMapView key={`${choice.model}|${choice.module}`} choice={choice}
                                title={scopeTitle} onOpenType={openListOfType} />,
                        }]} />
                )}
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
                    activeKey={view === "map" ? "explore" : view}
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
                    ]}
                />
            </div>
        </TonedPage>
    );
};
