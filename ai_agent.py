
from google import genai
from google.genai import types


def ask_ai(question, df, api_key):

    client = genai.Client(api_key=api_key)

    def get_business_summary() -> dict:
        """Calculate overall business performance."""
        sales = float(df["Sales"].sum())
        profit = float(df["Profit"].sum())

        return {
            "Total Sales": sales,
            "Total Profit": profit,
            "Total Quantity": int(df["Quantity"].sum()),
            "Profit Margin": profit / sales * 100 if sales else 0,
            "Average Discount": float(df["Discount"].mean() * 100)
        }

    def get_category_sales() -> dict:
        """Calculate sales by product category."""
        return df.groupby("Category")["Sales"].sum().to_dict()

    def get_region_profit() -> dict:
        """Calculate profit by region."""
        return df.groupby("Region")["Profit"].sum().to_dict()

    def get_loss_making_subcategories() -> dict:
        """Identify unprofitable product subcategories."""
        profit = df.groupby("Sub-Category")["Profit"].sum()
        return profit[profit < 0].to_dict()

    def get_segment_sales() -> dict:
        """Calculate sales by customer segment."""
        return df.groupby("Segment")["Sales"].sum().to_dict()

    def get_discount_analysis() -> list[dict]:
        """Analyze sales and profit at different discounts."""
        return df.groupby("Discount")[
            ["Sales", "Profit"]
        ].sum().reset_index().to_dict("records")

    chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction="""
            You are BizAnalyst AI, a professional
            Business Data Analyst.

            Use the available analytical tools.
            Always use actual calculated data.
            Never invent numbers.
            Do not assume trends without dates.
            Do not claim causation from correlation.
            If information is unavailable, say so.

            Provide clear business insights and
            practical recommendations.

            Use USD instead of dollar symbols.
            Use simple English and Markdown formatting.
            """,
            tools=[
                get_business_summary,
                get_category_sales,
                get_region_profit,
                get_loss_making_subcategories,
                get_segment_sales,
                get_discount_analysis
            ]
        )
    )

    response = chat.send_message(question)

    return response.text
