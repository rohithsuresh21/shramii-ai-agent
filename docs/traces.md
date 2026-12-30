# LangSmith execution traces

Two recorded executions demonstrate the scheduling workflow and its failure handling. Both use fictional fixtures, the mock model provider, and in-memory storage; they do not establish live model inference or database connectivity.

| Scenario | Observed result | Trace |
| --- | --- | --- |
| Successful rescheduling | Booking B001 moves from T01 (09:00) to T03 (14:00); W001 takes the released slot. | [Successful execution](https://smith.langchain.com/public/943e36fa-2970-44c1-aac8-a42bc9293f13/r) |
| Model timeout | An intentionally simulated model timeout produces a failed child run; the workflow recovers through human escalation. | [Failed model run](https://smith.langchain.com/public/eca7c574-7a4a-4ee0-962a-5494e607b93e/r) |

The failed child run is shared directly to expose the captured error. The enclosing workflow handles that error and returns a controlled response rather than crashing.

Configure LangSmith credentials locally and never commit API keys. Use fictional or appropriately redacted fixtures for publicly shared traces.
