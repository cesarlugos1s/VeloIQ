/** A question box about the chosen model, module or whole application, with the answer under it. Nothing is stored. */
import React, { lazy, Suspense, useState } from "react";
import { Alert, Button, Input, Space, Spin } from "antd";
import { useApiUrl } from "@refinedev/core";
import { httpClient } from "../../providers/httpClient";
import { translate, type PersonalizationScopeChoice } from "./personalizationConsoleData";

const ReactMarkdown = lazy(() => import("react-markdown").then((m) => ({ default: m.default })));

// spec: ask-questions-about-personalizations-in-the-personalization-console :: Question box for the chosen model, module or application
export const AskAboutPersonalizations: React.FC<{ choice: PersonalizationScopeChoice }> = ({ choice }) => {
    const apiUrl = useApiUrl();
    const [question, setQuestion] = useState("");
    const [answer, setAnswer] = useState("");
    const [failure, setFailure] = useState("");
    const [asking, setAsking] = useState(false);

    // spec: ask-questions-about-personalizations-in-the-personalization-console :: Nothing is created by asking
    const ask = async () => {
        if (!question.trim() || asking) return;
        setAsking(true);
        setAnswer("");
        setFailure("");
        try {
            const response = await httpClient.post(`${apiUrl}/veloiq/personalization-console/question`, {
                question, model: choice.model, module: choice.model ? null : choice.module,
            });
            setAnswer(response.data.answer);
        } catch (error: any) {
            // spec: ask-questions-about-personalizations-in-the-personalization-console :: Language model cannot be reached
            setFailure(error?.response?.data?.detail ?? translate("The request could not be completed."));
        } finally {
            setAsking(false);
        }
    };

    return (
        <div className="jm-panel-box" style={{ padding: "4px 8px", marginBottom: 6 }}>
            <Space.Compact style={{ width: "100%" }}>
                <Input.TextArea autoSize={{ minRows: 1, maxRows: 4 }} maxLength={1000} value={question}
                    placeholder={translate("Ask what the application does")}
                    onChange={(event) => setQuestion(event.target.value)}
                    onPressEnter={(event) => { if (!event.shiftKey) { event.preventDefault(); void ask(); } }} />
                <Button type="primary" loading={asking} disabled={!question.trim()} onClick={() => void ask()}>
                    {translate("Ask")}
                </Button>
            </Space.Compact>
            {answer && (
                <Suspense fallback={<Spin size="small" />}>
                    {/* No images or links: an answer must not load or lead anywhere outside the application. */}
                    <div style={{ marginTop: 4 }}>
                        <ReactMarkdown disallowedElements={["img", "a"]} unwrapDisallowed>{answer}</ReactMarkdown>
                    </div>
                </Suspense>
            )}
            {failure && <Alert type="error" showIcon message={failure} style={{ marginTop: 6 }} />}
        </div>
    );
};
