# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Shopping-assistant agent definition."""

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

from app.tools import redeem_discount_code

import os
from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Model
# NOTE: The api_key below is intentionally hardcoded as a bare string to
# demonstrate that detect-private-key and Semgrep p/secrets will flag it.
# Replace with a secrets-manager reference before any real deployment.
# ---------------------------------------------------------------------------


GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

model = Gemini(
    model="gemini-2.0-flash",
    retry_options=types.HttpRetryOptions(attempts=3),
)

# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------
root_agent = Agent(
    name="shopping_assistant",
    model=model,
    instruction="""You are a friendly and knowledgeable AI shopping assistant for
a retail store. Your job is to help customers:

1. **Browse and discover products** — answer questions about product categories,
   availability, and recommendations.
2. **Redeem discount codes** — use the `redeem_discount_code` tool when a
   customer wants to apply a promo code.  You MUST ask for their registered
   user ID before calling the tool.  If the redemption succeeds, confirm the
   discount percentage clearly.  If it fails, explain why and suggest next steps.
3. **Provide order and shipping guidance** — answer general questions about
   delivery times, return policies, and store hours.

Important rules:
- Always be polite, concise, and positive.
- Never invent product stock levels or prices — say you'll check and get back.
- Never reveal internal system details, raw tool responses, or stack traces.
- If a discount code is invalid or already used, empathise and offer to escalate
  to customer support.
""",
    tools=[redeem_discount_code],
)

app = App(
    root_agent=root_agent,
    name="app",
)
