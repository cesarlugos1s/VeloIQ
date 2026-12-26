/** The console's left panel: the whole application, then each module with its models. */
import React, { useEffect, useState } from "react";
import { Tree } from "antd";
import type { ModelDef } from "../../components/DynamicResource/types";
import { hasModelDefinition, labelOfModel, translate, type PersonalizationModule, type PersonalizationScopeChoice } from "./personalizationConsoleData";

const APPLICATION_KEY = "application";

// spec: explore-personalizations-by-model-module-and-application :: Three panes
export const PersonalizationScopePanel: React.FC<{
    modules: PersonalizationModule[];
    allModels: ModelDef[];
    choice: PersonalizationScopeChoice;
    onChoose: (choice: PersonalizationScopeChoice) => void;
}> = ({ modules, allModels, choice, onChoose }) => {
    const selectedKey = choice.model ? `model:${choice.model}` : choice.module ? `module:${choice.module}` : APPLICATION_KEY;
    // Modules start collapsed; only the one holding the chosen model is opened, so the choice stays in sight.
    // spec: explore-personalizations-by-model-module-and-application :: Modules collapsed by default
    const moduleOfChoice = modules.find((module) => choice.model && module.models.includes(choice.model))?.key;
    const [expandedKeys, setExpandedKeys] = useState<React.Key[]>([]);
    useEffect(() => {
        if (!moduleOfChoice) return;
        const key = `module:${moduleOfChoice}`;
        setExpandedKeys((current) => (current.includes(key) ? current : [...current, key]));
    }, [moduleOfChoice]);
    const treeData = [
        { key: APPLICATION_KEY, title: translate("Whole application") },
        ...modules.map((module) => ({
            key: `module:${module.key}`,
            title: module.label,
            children: module.models.filter((model) => hasModelDefinition(model, allModels)).map((model) => ({ key: `model:${model}`, title: labelOfModel(model, allModels) })),
        })),
    ];
    return (
        <Tree
            blockNode
            expandedKeys={expandedKeys}
            onExpand={setExpandedKeys}
            selectedKeys={[selectedKey]}
            treeData={treeData}
            onSelect={(keys) => {
                const key = String(keys[0] ?? "");
                if (key.startsWith("model:")) onChoose({ model: key.slice("model:".length), module: null });
                else if (key.startsWith("module:")) onChoose({ model: null, module: key.slice("module:".length) });
                else if (key === APPLICATION_KEY) onChoose({ model: null, module: null });
            }}
        />
    );
};
