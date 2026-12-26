/** How many personalizations of each type every model has, with the standard crosstab view type. */
import React, { useEffect, useMemo, useState } from "react";
import { Button, Select, Space, Spin, theme } from "antd";
import { PlusOutlined } from "@ant-design/icons";
import { useApiUrl } from "@refinedev/core";
import { useNavigate } from "react-router-dom";
import { CrosstabTable } from "../../components/DynamicResource/analysis/CrosstabTable";
import type { ModelDef } from "../../components/DynamicResource/types";
import { httpClient } from "../../providers/httpClient";
import {
    hasModelDefinition, labelOfModel, PERSONALIZATION_COVERAGE_RESOURCE_NAME, translate, type PersonalizationGroup,
} from "./personalizationConsoleData";

/** More rows than any application has pairs of model and type: the crosstab needs them all. */
const ALL_COVERAGE_ROWS = 100000;

// spec: show-personalization-coverage-in-a-crosstab :: Coverage crosstab
export const PersonalizationCoverageView: React.FC<{
    coverageModel: ModelDef;
    allModels: ModelDef[];
    /** The whole application's groups, which say what the user may add. */
    groups: PersonalizationGroup[];
    onOpenElements: (model: string, elementTypeKey: string) => void;
}> = ({ coverageModel, allModels, groups, onOpenElements }) => {
    const apiUrl = useApiUrl();
    const navigate = useNavigate();
    const { token } = theme.useToken();
    const [rows, setRows] = useState<any[] | null>(null);
    const [moduleKeys, setModuleKeys] = useState<string[]>([]);
    const [lanes, setLanes] = useState<string[]>([]);

    useEffect(() => {
        void httpClient
            .get(`${apiUrl}/${PERSONALIZATION_COVERAGE_RESOURCE_NAME}`, { params: { _start: 0, _end: ALL_COVERAGE_ROWS } })
            .then((response) => setRows(response.data))
            .catch(() => setRows([]));
    }, [apiUrl]);

    // spec: show-personalization-coverage-in-a-crosstab :: Coverage filters
    const shownRows = useMemo(() => (rows ?? []).filter((row) =>
        hasModelDefinition(row.model, allModels) && (!moduleKeys.length || moduleKeys.includes(row.module_key)) && (!lanes.length || lanes.includes(row.lane))), [rows, moduleKeys, lanes, allModels]);

    if (rows === null) return <Spin />;
    const optionsOf = (valueKey: string, labelKey: string) =>
        Array.from(new Map(rows.map((row) => [row[valueKey], row[labelKey]])), ([value, label]) => ({ value, label }));
    // A column's value is the type's label: find its key, and the group that knows how to add one.
    const typeKeyOfLabel = new Map(rows.map((row) => [row.element_type, row.element_type_key]));

    // spec: show-personalization-coverage-in-a-crosstab :: Adding from an empty cell
    const renderEmptyCell = (model: string, typeLabel: string) => {
        const group = groups.find((candidate) => candidate.element_type_key === typeKeyOfLabel.get(typeLabel));
        // A group of the whole application has an add address only for types the user may add.
        if (!group?.add_url) return null;
        return (
            <Button size="small" icon={<PlusOutlined />} aria-label={`${translate("Add")}: ${group.label}`}
                title={`${translate("Add")}: ${group.label}`}
                onClick={() => {
                    void httpClient
                        .get(`${apiUrl}/veloiq/personalization-console/scope`, { params: { model } })
                        .then((response) => {
                            const modelGroup = (response.data.groups as PersonalizationGroup[])
                                .find((candidate) => candidate.element_type_key === group.element_type_key);
                            if (modelGroup?.add_url) navigate(modelGroup.add_url);
                        });
                }} />
        );
    };

    return (
        <>
            <Space style={{ marginBottom: 6 }} wrap>
                <Select mode="multiple" allowClear size="small" style={{ minWidth: 220 }} placeholder={translate("Module")}
                    value={moduleKeys} onChange={setModuleKeys} options={optionsOf("module_key", "module")} />
                <Select mode="multiple" allowClear size="small" style={{ minWidth: 220 }} placeholder={translate("Lane")}
                    value={lanes} onChange={setLanes} options={optionsOf("lane", "lane")} />
            </Space>
            <CrosstabTable
                rows={shownRows}
                rowField="model"
                colField="element_type"
                colField3="lane"
                cellFieldKeys={["number"]}
                cellFieldLabels={{ number: translate("Number") }}
                allFields={coverageModel.fields}
                allModels={allModels}
                summaryFn="sum"
                formatCategoryValue={(field, row) => {
                    const value = field ? row[field.key] : undefined;
                    return field?.key === "model" ? labelOfModel(String(value), allModels) : String(value ?? "");
                }}
                numericBarColor={token.colorPrimaryBg}
                // spec: show-personalization-coverage-in-a-crosstab :: From a cell to the elements
                onCellActivate={(model, typeLabel) => {
                    const elementTypeKey = typeKeyOfLabel.get(typeLabel);
                    const row = rows.find((candidate) => candidate.model === model && candidate.element_type_key === elementTypeKey);
                    if (row?.number > 0 && elementTypeKey) onOpenElements(model, elementTypeKey);
                }}
                renderEmptyCell={renderEmptyCell}
            />
        </>
    );
};
