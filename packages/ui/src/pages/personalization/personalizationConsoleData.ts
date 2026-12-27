/** What the Personalization Console's views share: the server's shapes, names and translation. */
import { useCallback, useEffect, useState } from "react";
import { useApiUrl } from "@refinedev/core";
import { httpClient } from "../../providers/httpClient";
import type { ModelDef } from "../../components/DynamicResource/types";

// Resolved when called (not when the file loads), so the host's translations are always the current ones.
export const translate = (text: string): string => {
    const hostTranslate = (window as any)._;
    return typeof hostTranslate === "function" ? (hostTranslate(text) as string) : text;
};

export const PERSONALIZATION_ELEMENTS_RESOURCE_NAME = "veloiq_personalization_elements";
export const PERSONALIZATION_COVERAGE_RESOURCE_NAME = "veloiq_personalization_coverage";

/** The model, the module or (with neither) the whole application the console shows. */
export interface PersonalizationScopeChoice {
    model: string | null;
    module: string | null;
}

export interface PersonalizationGroupList {
    scope: string;
    count: number;
}

export interface PersonalizationGroup {
    element_type_key: string;
    label: string;
    lane: string;
    lane_label: string;
    module_group: string;
    module_group_label: string;
    add_url: string | null;
    could_not_be_listed: boolean;
    lists: PersonalizationGroupList[];
}

export interface PersonalizationModule {
    key: string;
    name: string;
    label: string;
    models: string[];
}

export interface PersonalizationScopeContent {
    is_administrator: boolean;
    can_ask_questions: boolean;
    modules: PersonalizationModule[];
    groups: PersonalizationGroup[];
    needs_attention_groups: PersonalizationGroup[];
    badges: { model: string; label: string }[];
}

/** True when the page has the definition of the model stored in `tableName`; link tables have none. */
export function hasModelDefinition(tableName: string, allModels: ModelDef[]): boolean {
    return allModels.some((candidate) => candidate.resource === tableName);
}

/** The label of the model stored in `tableName`, or the name itself when the page has no definition of it. */
export function labelOfModel(tableName: string, allModels: ModelDef[]): string {
    const model = allModels.find((candidate) => candidate.resource === tableName)
        ?? allModels.find((candidate) => candidate.name?.toLowerCase() === tableName.replace(/_/g, "").toLowerCase());
    return model?.label ? translate(model.label) : tableName;
}

/** The groups of one scope, read again whenever the scope changes. */
export function usePersonalizationScope(choice: PersonalizationScopeChoice) {
    const apiUrl = useApiUrl();
    const [content, setContent] = useState<PersonalizationScopeContent | null>(null);
    const [failed, setFailed] = useState(false);
    const reload = useCallback(async () => {
        try {
            const params: Record<string, string> = {};
            if (choice.model) params.model = choice.model;
            else if (choice.module) params.module = choice.module;
            const response = await httpClient.get(`${apiUrl}/veloiq/personalization-console/scope`, { params });
            setContent(response.data);
            setFailed(false);
        } catch {
            setFailed(true);
        }
    }, [apiUrl, choice.model, choice.module]);
    useEffect(() => { void reload(); }, [reload]);
    return { content, failed, reload };
}

/** Open a page of the application in a new tab, so the console keeps its place. */
// spec: explore-personalizations-by-model-module-and-application :: Open and Edit in a new tab
export const openInNewTab = (address: string): void => { window.open(address, "_blank", "noopener"); };
