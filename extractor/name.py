from gliner import GLiNER

model = None

def get_model(model_name="gliner"):
    global model
    if model is None:
        model = GLiNER.from_pretrained("urchade/gliner_medium-v2.1")
    return model


def extract_name(text):

    lines = text.splitlines()[0:10]  # Limit to first 10 lines

    text = " ".join(lines)
    model = get_model()
    result = model.predict_entities(text, entity_types=["PERSON"],threshold=0.5)
    if result:
        return result[0]["text"]
    else:
        return None
