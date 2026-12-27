## Design

- `POST /api/veloiq/personalization-console/question` takes the question and, optionally, a model or a module, and returns the answer.
- The inventory holds type, name, status and details, filtered as the console filters it.
- A provider gives details through an optional `describe_personalization_elements(context, element_keys)` returning `{element_key: text}`; listing stays as cheap as today.
- The language model is the registered `PersonalizationLanguageModel`, asked once through `answer_structured`.
- Nothing is stored.
