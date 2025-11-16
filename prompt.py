
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from llm.model import get_groq_llm

# Initialize Groq LLM
llm = get_groq_llm()

# Parser to extract only string output
parser = StrOutputParser()

# 3. Ranking chain for LLM to select top 2 resources
# ---------------------------
ranking_prompt_template = """
You are a helpful assistant that selects the most relevant resources for a student.

Student name: {name}
Student interests: {interests}

Available resources:
{resources_text}

Task:
Pick the top 2 resources that best match the student's interests.
Return only a numbered list in the format:

1. Resource Title (URL)
2. Resource Title (URL)
"""
ranking_chain = PromptTemplate(
    input_variables=["name", "interests", "resources_text"],
    template=ranking_prompt_template
) | llm | parser


email_prompt_template = """
You are an email copywriter.

Student name: {name}

Here are some resources for the student:
{resources_text}

Task:
Write a friendly but professional HTML email notifying the student of these resources.

- Use <p> tags for paragraphs
- List the resources inside <ul><li>…</li></ul>
- Make resource titles bold using <b>…</b>
- Include clickable links with <a href="…">…</a>
- Return only the HTML body (no <html> or <body> tags)

<p>If you're interested in exploring these resources further, feel free to visit the links and take action as appropriate.</p>
<p>Best regards,<br>
The Resource Alert Team</p>
"""
email_chain = PromptTemplate(
    input_variables=["name", "resources_text"],
    template=email_prompt_template
) | llm | parser


# ---------------- WhatsApp Prompt ----------------
whatsapp_prompt_template = """
You are a helpful assistant that formats recommended resources for WhatsApp.

Student name: {name}

Input resources:
{resources_text}

Task:
- Generate a clean, numbered bullet list of resources.
- Each item should be short and may include a clickable URL in parentheses.
- Do NOT include greetings, signatures, or 'Reply STOP…'.
- Shorten long URLs where possible (just show main domain if extremely long).

Example output:
1. Ekiti Knowledge Zone Project (https://mapafrica.afdb.org)
2. $80 million AfDB investment (https://afdb.org)

Now generate the WhatsApp resource list:
"""
whatsapp_chain = PromptTemplate(
    input_variables=["name", "resources_text"],
    template=whatsapp_prompt_template
) | llm | parser
# ---------------- SMS Prompt ----------------
sms_prompt_template = """
Write a very short SMS for {name} listing key resources:
{resources_text}

Keep it concise and suitable for SMS.
"""
sms_chain = PromptTemplate(
    input_variables=["name", "resources_text"],
    template=sms_prompt_template
) | llm | parser
