
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import (
    create_agent_card_routes,
    create_jsonrpc_routes
)
from a2a.server.tasks import InMemoryTaskStore
from a2a.helpers import new_text_message
from a2a.types import (
    AgentCard,
    AgentSkill,
    AgentCapabilities,
    AgentInterface,
    Role
)
from starlette.applications import Starlette


class AccuracyReviewerAgent(AgentExecutor):

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ):

        # Read the message received from another agent
        message = context.message

        received_text = ""

        if message:
            for part in message.parts:
                if part.text:
                    received_text += part.text + "\n"

        if received_text.strip():

            result = (
                "Accuracy Reviewer received the content:\n"
                + received_text
                + "\nStatus: Received for review."
            )

        else:
            result = "No text received for review."

        # Send the response
        response = new_text_message(
            text=result,
            role=Role.ROLE_AGENT
        )

        await event_queue.enqueue_event(response)

    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ):
        raise NotImplementedError(
            "Cancellation is not supported."
        )


# Define the agent's skill
skill = AgentSkill(
    id="accuracy_review",
    name="Accuracy Review",
    description="Receives study material for accuracy review.",
    tags=["accuracy", "review"],
    examples=["Review this study material."]
)


# Describe the agent
agent_card = AgentCard(
    name="Accuracy Reviewer Agent",
    description="A separate agent for reviewing study material.",
    version="1.0.0",
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    capabilities=AgentCapabilities(streaming=False),
    supported_interfaces=[
        AgentInterface(
            protocol_binding="JSONRPC",
            url="http://localhost:9000/"
        )
    ],
    skills=[skill]
)


# Configure request handling
request_handler = DefaultRequestHandler(
    agent_executor=AccuracyReviewerAgent(),
    task_store=InMemoryTaskStore(),
    agent_card=agent_card
)


# Create the A2A server routes
routes = []

routes.extend(
    create_agent_card_routes(agent_card)
)

routes.extend(
    create_jsonrpc_routes(request_handler, "/")
)


app = Starlette(routes=routes)
