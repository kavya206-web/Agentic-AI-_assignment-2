
import asyncio
import httpx

from a2a.client import (
    A2ACardResolver,
    ClientConfig,
    create_client
)

from a2a.helpers import new_text_message
from a2a.types.a2a_pb2 import Role, SendMessageRequest


async def send_to_reviewer(text):

    async with httpx.AsyncClient() as httpx_client:

        # Find the separate reviewer agent
        resolver = A2ACardResolver(
            httpx_client=httpx_client,
            base_url="http://127.0.0.1:9000"
        )

        agent_card = await resolver.get_agent_card()

        # Connect to the reviewer
        client = await create_client(
            agent=agent_card,
            client_config=ClientConfig(streaming=False)
        )

        # Prepare the message
        message = new_text_message(
            text,
            role=Role.ROLE_USER
        )

        request = SendMessageRequest(
            message=message
        )

        # Send the message and collect the response
        responses = []

        async for response in client.send_message(request):
            responses.append(str(response))

        await client.close()

        return "\n".join(responses)


def review_with_a2a(text):

    return asyncio.run(send_to_reviewer(text))
