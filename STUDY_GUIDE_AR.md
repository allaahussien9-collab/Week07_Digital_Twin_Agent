# خطة فهم المشروع بعد التشغيل

1. tools.py: نفهم Function مقابل JSON Schema، وسبب DISPATCH والتحقق من arguments.
2. Calculator: نفهم ast.parse، الأنواع المسموحة، وحدود الحجم والعمليات.
3. agent.py: نمشي على user ثم assistant/tool_calls ثم tool/tool_call_id ثم final answer.
4. نجرب عدة أدوات في رد واحد، ونفهم الفرق بين iteration وعدد الأدوات.
5. config.py: نفرق بين context وsystem prompt وبيانات البيئة.
6. نفهم موافقة المستخدم: الكود هو اللي يمنع التنفيذ، مش تعليمات الموديل وحدها.
7. app.py: نربط message وhistory وcheckboxes بـ run_agent.
8. tests: نقرأ Fake model ونفهم ليه بنختبر من غير استهلاك API.
9. النشر: نفرق بين GitHub وSpace وSecrets وPublic URL.

أسئلة المناقشة:
- Who executes a tool? My Python code, after validation and dispatch.
- Does JSON Schema execute anything? No. It describes the expected tool arguments.
- Why append the assistant message first? It introduces the tool-call IDs that results answer.
- Why not eval? The calculator only traverses permitted AST nodes and bounded operations.
- Is OpenAI SDK an agent framework here? No; the loop and dispatch are our own code.
- Is this RAG? The short bio is inserted directly; there is no vector retrieval pipeline.
- What stops an endless loop? At most eight model requests per run.
- What happens without notification keys? An explicitly labelled print fallback, not a sent push.

حالة النسخة: التنفيذ جاهز للاختبارات المحلية. النجاح في الاختبارات الوهمية لا يعني
نجاح OpenAI أو الإشعارات أو النشر العام. النبذة المهنية مسودة للمراجعة قبل النشر.
