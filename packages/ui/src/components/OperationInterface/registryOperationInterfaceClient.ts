/** The operation interface's client for the shared connection registry of the VeloIQ framework (`/api/registry`). */
import { API_URL } from "../../providers/constants";
import { authenticatedFetch } from "../../utils/authenticatedFetch";
import type { DescriptionSource, DiscoveredOperation, OperationCall, OperationDiscoveryResult, OperationInterfaceClient, OperationTestResult } from "./operationInterfaceTypes";

/** Read the message of a failed answer. */
async function failureMessage(response: Response, fallback: string): Promise<string> {
    const body = await response.json().catch(() => ({}));
    return typeof body?.detail === "string" ? body.detail : fallback;
}

/** Convert an operation the registry answers (its own field names) to the shape the screens read. */
export function discoveredFromRegistryOperation(operation: any): DiscoveredOperation {
    let schema: any = {};
    try { schema = operation.parameters_schema ? JSON.parse(operation.parameters_schema) : {}; } catch { schema = {}; }
    let output: any = {};
    try { output = operation.response_schema ? JSON.parse(operation.response_schema) : {}; } catch { output = {}; }
    return {
        ...operation,
        http_method: operation.http_method || operation.method,
        summary: operation.summary || operation.description || "",
        description: operation.description || "",
        parameters: operation.parameters || { path: schema.path || [], query: schema.query || [] },
        request_body: operation.request_body ?? schema.body ?? null,
        response_type: operation.response_type || output.type || undefined,
    };
}

/** The request that names a description: the content of the file, or the address. */
async function descriptionBody({ address, file }: DescriptionSource): Promise<Record<string, any>> {
    return file ? { content: await file.text() } : { address };
}

function postJson(path: string, body: unknown) {
    return authenticatedFetch(`${API_URL}${path}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
}

/**
 * Discovery and test through `/api/registry`. A description is previewed first; when the content is not a description the
 * address is treated as one endpoint and discovered. A test needs a recorded operation, so `testOperation` takes the id of
 * the operation from `operationId`.
 */
export function createRegistryOperationInterfaceClient(options: { operationId?: () => number | undefined } = {}): OperationInterfaceClient {
    return {
        async discoverOperations({ address, file }): Promise<OperationDiscoveryResult> {
            const preview = await postJson("/registry/openapi-previews", await descriptionBody({ address, file }));
            if (preview.ok) {
                const { operations, warnings, suggestions } = await preview.json();
                const baseUrl = suggestions?.base_url;
                return {
                    operations: (operations || []).map((operation: any) => discoveredFromRegistryOperation(baseUrl ? { ...operation, base_url: baseUrl } : operation)),
                    warnings: warnings || [],
                    suggestions,
                };
            }
            if (file || !address) throw new Error(await failureMessage(preview, "Import failed"));
            const discovery = await authenticatedFetch(`${API_URL}/registry/operation-discoveries`, {
                method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url: address }),
            });
            if (!discovery.ok) throw new Error(await failureMessage(discovery, "Import failed"));
            const found = discoveredFromRegistryOperation(await discovery.json());
            return { operations: [found], warnings: found.notice ? [found.notice] : [] };
        },
        async describeOperations(input, chosen): Promise<OperationDiscoveryResult> {
            const response = await postJson("/registry/openapi-operation-details", {
                ...(await descriptionBody(input)),
                operations: chosen.map((operation) => ({ method: operation.http_method || operation.method, path: operation.path })),
            });
            if (!response.ok) throw new Error(await failureMessage(response, "Import failed"));
            const { operations, warnings } = await response.json();
            return { operations: (operations || []).map(discoveredFromRegistryOperation), warnings: warnings || [] };
        },
        async testOperation(_call: OperationCall, confirmMutation: boolean): Promise<OperationTestResult> {
            const operationId = options.operationId?.();
            if (operationId === undefined) throw new Error("Record the operation before testing it.");
            const response = await authenticatedFetch(`${API_URL}/registry/operations/${operationId}/tests`, {
                method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ confirm_mutation: confirmMutation }),
            });
            if (!response.ok) throw new Error(await failureMessage(response, "Test request failed"));
            return response.json();
        },
    };
}
