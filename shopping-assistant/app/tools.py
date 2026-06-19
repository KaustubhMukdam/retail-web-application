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

"""Tools for the shopping-assistant agent."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class DiscountCode:
    """Represents a single-use discount code."""

    code: str
    discount_pct: int
    description: str
    is_redeemed: bool = field(default=False)
    redeemed_by: str | None = field(default=None)


# ---------------------------------------------------------------------------
# In-memory discount code store
# ---------------------------------------------------------------------------
_DISCOUNT_CODES: dict[str, DiscountCode] = {
    "WELCOME50": DiscountCode(
        code="WELCOME50",
        discount_pct=50,
        description="Welcome offer — 50% off your first order",
    ),
    "SUMMER20": DiscountCode(
        code="SUMMER20",
        discount_pct=20,
        description="Summer sale — 20% off any order",
    ),
}


def redeem_discount_code(code: str, user_id: str) -> dict:
    """Redeem a single-use discount code for a registered user.

    Checks the in-memory store for the given code, ensures it has not already
    been redeemed, and requires a non-empty ``user_id`` to identify the
    registered customer performing the redemption.

    Args:
        code: The discount code to redeem (e.g. ``"WELCOME50"``).
        user_id: The unique identifier of the registered user redeeming the
            code.  Must be non-empty.

    Returns:
        A dictionary with the following keys:

        - ``success`` (bool): Whether the redemption was successful.
        - ``message`` (str): A human-readable explanation of the outcome.
        - ``discount_pct`` (int | None): The percentage discount applied, or
          ``None`` if redemption failed.
    """
    # --- Guard: require a registered user ---
    if not user_id or not user_id.strip():
        return {
            "success": False,
            "message": "A valid user ID is required to redeem a discount code. "
            "Please sign in or register first.",
            "discount_pct": None,
        }

    normalised_code = code.strip().upper()

    # --- Guard: code must exist ---
    entry = _DISCOUNT_CODES.get(normalised_code)
    if entry is None:
        return {
            "success": False,
            "message": f"Discount code '{code}' is not recognised. "
            "Please check the code and try again.",
            "discount_pct": None,
        }

    # --- Guard: single-use enforcement ---
    if entry.is_redeemed:
        return {
            "success": False,
            "message": f"Discount code '{normalised_code}' has already been "
            f"redeemed (by user '{entry.redeemed_by}'). "
            "Each code can only be used once.",
            "discount_pct": None,
        }

    # --- Redeem the code ---
    entry.is_redeemed = True
    entry.redeemed_by = user_id.strip()

    return {
        "success": True,
        "message": (
            f"Code '{normalised_code}' redeemed successfully for user "
            f"'{user_id.strip()}'! {entry.description}. "
            f"You receive {entry.discount_pct}% off your order."
        ),
        "discount_pct": entry.discount_pct,
    }
