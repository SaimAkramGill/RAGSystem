from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from .kb_engine import KBEngine

class ActionAgenticRAG(Action):
    def name(self) -> Text:
        return "action_agentic_rag"

    def __init__(self):
        print("ActionAgenticRAG: initializing KBEngine...")
        self.rag = KBEngine()
        print(f"ActionAgenticRAG: KBEngine initialized. Has search? {hasattr(self.rag, 'search')}")

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        query = tracker.latest_message.get('text')
        print(f"ActionAgenticRAG: Received query: {query}")
        
        if not query:
            dispatcher.utter_message(text="I didn't catch that question.")
            return []
        
        try:
            print("ActionAgenticRAG: Calling generate_answer...")
            answer = self.rag.generate_answer(query)
            print("ActionAgenticRAG: Answer generated.")
            dispatcher.utter_message(text=answer)
        except Exception as e:
            import traceback
            traceback.print_exc()
            error_msg = f"I encountered an error accessing the knowledge base: {str(e)}"
            print(error_msg)
            dispatcher.utter_message(text=error_msg)
            
        return []
