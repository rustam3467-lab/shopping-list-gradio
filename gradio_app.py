import gradio as gr

from llm import handle_shopping_list


def generate(dish: str, portions: str, output_format: str, last_result: str):
    portions_int = int(portions)
    result = handle_shopping_list(dish, portions_int, output_format)

    error_md = ""
    shopping_md = last_result

    if result.ok:
        shopping_md = result.message
        error_md = ""
    else:
        error_md = f"⚠️ {result.message}"

    new_last = last_result if not result.ok else result.message
    return error_md, shopping_md, new_last


with gr.Blocks(title="Генератор списка покупок") as demo:
    gr.Markdown("# 🛒 Генератор списка покупок")
    gr.Markdown(
        "Введите название блюда, укажите количество порций и выберите формат — получите готовый список."
    )

    with gr.Row():
        with gr.Column(scale=1):
            dish_input = gr.Textbox(
                label="Что приготовить",
                placeholder="Например: борщ",
                lines=2,
            )
            portions_dropdown = gr.Dropdown(
                choices=["1", "2", "4", "6"],
                value="2",
                label="На сколько человек",
            )
            format_dropdown = gr.Dropdown(
                choices=["Список продуктов", "Список + шаги"],
                value="Список продуктов",
                label="Формат вывода",
            )
            submit_btn = gr.Button("Сгенерировать список покупок", variant="primary")

        with gr.Column(scale=2):
            error_md = gr.Markdown(label="Статус")
            shopping_md = gr.Textbox(label="Список покупок", lines=10, interactive=False)

    last_result = gr.State("")

    submit_btn.click(
        fn=generate,
        inputs=[dish_input, portions_dropdown, format_dropdown, last_result],
        outputs=[error_md, shopping_md, last_result],
    )

    dish_input.submit(
        fn=generate,
        inputs=[dish_input, portions_dropdown, format_dropdown, last_result],
        outputs=[error_md, shopping_md, last_result],
    )

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7865, share=False)
