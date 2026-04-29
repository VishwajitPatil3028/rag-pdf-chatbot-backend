# import os
# from dotenv import load_dotenv
# from openai import OpenAI

# from app.services.rag_service import RAGService
# from app.services.memory_service import MemoryService

# load_dotenv()

# client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# class ChatService:

#     @staticmethod
#     async def get_answer(question: str, session_id: str) -> str:
#         try:
#             history = MemoryService.get_history(session_id)

#             context = RAGService.retrieve_context(question, user_id)

#             messages = [
#                 {
#                     "role": "system",
#                     "content": "Answer based on context. If unknown, say I don't know.",
#                 }
#             ]

#             messages.extend(history)

#             messages.append(
#                 {
#                     "role": "user",
#                     "content": f"Context:\n{context}\n\nQuestion: {question}",
#                 }
#             )

#             # prompt = f"""
#             # You are a helpful assistant.

#             # Use ONLY the context below to answer the question.
#             # If the answer is not in context, say "I don't know".

#             # Context:
#             # {context}

#             # Question:
#             # {question}
#             # """

#             response = client.chat.completions.create(
#                 model="gpt-4o-mini",
#                 messages=messages,
#                 temperature=0.3,
#             )

#             answer = response.choices[0].message.content

#             MemoryService.add_message(session_id, "user", question)
#             MemoryService.add_message(session_id, "assistant", answer)

#             return answer

#         except Exception as e:
#             print("CHAT ERROR:", e)
#             return "Error processing request"

#     @staticmethod
#     async def stream_answer(question: str, session_id: str):
#         history = MemoryService.get_history(session_id)
#         context = RAGService.retrieve_context(question, user_id)

#         messages = [
#             {
#                 "role": "system",
#                 "content": "Answer based on context. If unknown, say I don't know.",
#             }
#         ]

#         messages.extend(history)

#         messages.append(
#             {
#                 "role": "user",
#                 "content": f"Context:\n{context}\n\nQuestion: {question}",
#             }
#         )

#         stream = client.chat.completions.create(
#             model="gpt-4o-mini",
#             messages=messages,
#             stream=True,
#         )

#         # ✅ ADD THIS
#         full_answer = ""

#         for chunk in stream:
#             if chunk.choices[0].delta.content:
#                 text = chunk.choices[0].delta.content

#                 # ✅ collect full response
#                 full_answer += text

#                 # ✅ stream to frontend
#                 yield text

#         # ✅ SAVE after streaming is done
#         MemoryService.add_message(session_id, "assistant", full_answer)
