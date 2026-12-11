import reflex as rx
from chatapp import style
from chatapp.state import State


def title(title:str) -> rx.Component:
    return rx.heading(title, font_size="2xl", font_weight="bold", margin_y="1em")

def qa(question: str, answer: str) -> rx.Component:
    return rx.box(
        rx.box(rx.text(question, style=style.question_style), text_align="right"),
        rx.box(rx.text(answer, style=style.answer_style), text_align="left"),
        margin_y="1em",
    )

def chat() -> rx.Component:
    return rx.box(
        rx.foreach(
            State.chat_history,
            lambda messages: qa(messages[0], messages[1]),
        )
    )

def action_bar() -> rx.Component:
    return rx.hstack(
        rx.input(
            value=State.question,
            disabled=State.processing,
            placeholder="Ask Questions related to finance, business and banking, I will answer them for you.",
            on_change=State.set_question,
            style=style.input_style,
        ),
        rx.button(
            "Ask",
            on_click=State.answer,
            loading=State.processing,
            style=style.button_style,
        ),
        width="100%",
    )


def index() -> rx.Component:
    return rx.center(
        rx.vstack(
            chat(),
            action_bar(),
            rx.cond(State.error != "", rx.text(State.error, color="red", role="alert")),
            width="100%",
            max_width="48em",
            padding="1em",
            align="stretch",
        )
    )

app = rx.App()
app.add_page(index)