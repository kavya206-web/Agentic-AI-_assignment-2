
import asyncio
import httpx

from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types.a2a_pb2 import Role, SendMessageRequest


async def main():

    # Connect to the separate Accuracy Reviewer Agent
    async with httpx.AsyncClient() as httpx_client:

        resolver = A2ACardResolver(
            httpx_client=httpx_client,
            base_url="http://127.0.0.1:9000"
        )

        # Fetch the agent card
        agent_card = await resolver.get_agent_card()

        print("Connected to:", agent_card.name)

        # Create A2A client
        client = await create_client(
            agent=agent_card,
            client_config=ClientConfig(streaming=False)
        )

        # Send a message to the reviewer
        message = new_text_message(
            "Please review this study material: "
            "Artificial Intelligence enables machines "
            "to perform tasks that normally require human intelligence.",
            role=Role.ROLE_USER
        )

        request = SendMessageRequest(message=message)

        print("\nSending message to Accuracy Reviewer...")

        # Receive the response
        async for response in client.send_message(request):
            print("\nAgent Response:")
            print(response)

        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
