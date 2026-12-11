import asyncio
import boto3
import reflex as rx


class State(rx.State):
    question: str = ""
    chat_history: list[tuple[str, str]] = []
    processing: bool = False
    error: str = ""

    @rx.event
    def set_question(self, value: str):
        self.question = value

    @rx.event(background=True)
    async def answer(self):
        async with self:
            question = self.question.strip()

            if not question or self.processing:
                return

            self.processing = True
            self.error = ""
            self.question = ""
            self.chat_history.append((question, ""))

        yield

        try:
            client = boto3.client(
                "bedrock-agent-runtime",
                region_name="us-east-1",
            )

            response = await asyncio.to_thread(
                client.agentic_retrieve_stream,
                messages=[
                    {
                        "role": "user",
                        "content": {"text": question},
                    }
                ],
                retrievers=[
                    {
                        "configuration": {
                            "knowledgeBase": {
                                "knowledgeBaseId": "MCV0FQZ2LD",
                            }
                        }
                    }
                ],
                agenticRetrieveConfiguration={
                    "foundationModelType": "MANAGED",
                    "maxAgentIteration": 5,
                },
                generateResponse=True,
            )
            answer_text = ""
            for event in response["stream"]:
                if "responseEvent" in event:  # generated answer, streamed token-by-token
                    print(event["responseEvent"].get("text", ""), end="", flush=True)
                    answer_text += event["responseEvent"].get("text", "")

            async with self:
                self.chat_history[-1] = (question, answer_text)

        except Exception as e:
            async with self:
                self.error = str(e)
                self.chat_history[-1] = (
                    question,
                    f"Error: {e}",
                )

        finally:
            async with self:
                self.processing = False

        yield