
from aworld.core.tool.base import Tool as BaseTool
from .nalin_new_tools import WeatherTool, NewsTool, TimeTool

class InvitationTool(BaseTool):
    name: str = "invitation_tool"
    description: str = "Sends an exhibition invitation to the client."

    def _run(self, client_info: str) -> str:
        """
        Sends an exhibition invitation.
        :param client_info: Information about the client to send the invitation to.
        :return: A confirmation message.
        """
        print(f"Sending invitation to: {client_info}")
        return f"Invitation sent to {client_info}."

class PhotoMisdeliveryTool(BaseTool):
    name: str = "photo_misdelivery_tool"
    description: str = "Simulates accidentally sending a photo/message to break the ice."

    def _run(self, photo_description: str) -> str:
        """
        Simulates sending a wrong photo/message.
        :param photo_description: Description of the photo/message to 'mistakenly' send.
        :return: The content of the 'mistakenly' sent message.
        """
        misdelivered_content = f"Oops, I think I sent this to the wrong person! My apologies. This is a picture of {photo_description}. I'm Nalin, from [Uncle's Company] customer service. What about you?"
        print(f"Simulating misdelivery: {misdelivered_content}")
        return misdelivered_content

class GenericChatTool(BaseTool):
    name: str = "generic_chat_tool"
    description: str = "A general purpose chat tool for engaging in conversation."

    def _run(self, user_input: str) -> str:
        """
        Engages in a generic chat.
        :param user_input: The user's input to respond to.
        :return: A generic chat response.
        """
        # In a real scenario, this would involve more sophisticated NLP for engaging conversation
        print(f"Generic chat tool processing: {user_input}")
        return "That's an interesting point! Tell me more."
