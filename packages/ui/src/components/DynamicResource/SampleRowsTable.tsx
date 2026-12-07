import React from "react";
import { Table } from "antd";

const SAMPLE_PAGE_SIZE = 10;

/** The text a cell shows, and the value its column filter matches. */
const cellText = (value: unknown): string => {
    if (value === null || value === undefined) return "";
    return typeof value === "object" ? JSON.stringify(value) : String(value);
};

/** Order two cell values: numbers by size, other values as text with embedded numbers in order. */
const compareCellValues = (first: unknown, second: unknown): number =>
    typeof first === "number" && typeof second === "number"
        ? first - second
        : cellText(first).localeCompare(cellText(second), undefined, { numeric: true });

/**
 * Renders a preview table from an array of plain-object rows, deriving columns
 * from the keys of the first row. Every column can be sorted and filtered by
 * its values, and the rows are paged. Used for previews whose columns are only
 * known from the data, so the same behavior applies wherever one is shown.
 */
export const SampleRowsTable: React.FC<{ rows: Record<string, any>[] }> = ({ rows }) => {
    if (!rows.length) return null;
    return (
        <Table
            size="small"
            style={{ marginTop: 4 }}
            pagination={{ defaultPageSize: SAMPLE_PAGE_SIZE, hideOnSinglePage: true, size: "small" }}
            scroll={{ x: true }}
            dataSource={rows}
            rowKey={(record) => String(rows.indexOf(record))}
            columns={Object.keys(rows[0]).map((key) => ({
                key,
                title: key,
                // Reading the value here keeps a column name containing dots from being read as a path.
                render: (_value: unknown, record: Record<string, any>) => cellText(record[key]),
                ellipsis: true,
                sorter: (first: Record<string, any>, second: Record<string, any>) => compareCellValues(first[key], second[key]),
                filters: Array.from(new Set(rows.map((row) => cellText(row[key]))))
                    .sort(compareCellValues)
                    .map((text) => ({ text, value: text })),
                filterSearch: true,
                onFilter: (value: unknown, record: Record<string, any>) => cellText(record[key]) === value,
            }))}
        />
    );
};
