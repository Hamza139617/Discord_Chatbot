import discord 
from discord import File
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os
from groq import Groq
import asyncio
from database import (
    showTable, insert_bug, update_bug, update_bug_status
    )
from bug_report import create_report
from create_email import write_email
from google import genai


load_dotenv()
token = os.getenv("DISCORD_TOKEN")
groq_token = os.getenv("GROQ_TOKEN")
gemini_token = os.getenv("GEMINI_TOKEN")

# creating the groq client

client = Groq(api_key=groq_token)
gemini_client = genai.Client(api_key=gemini_token)

handler = logging.FileHandler(filename="discord.log", mode="w", encoding="utf-8")
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"We are ready to go in {bot.user.name}")

@bot.event
async def on_member_join(member):
    """
    A message to show when a member joins
    """
    await member.send(f"Welcome to the server {member.name}")



@bot.command()
@commands.has_role("Project_manager")
async def assign(ctx, member: discord.Member, *, role_name):

    """
    This is for adding a role
    """

    role = discord.utils.get(ctx.guild.roles, name=role_name)

    if role:
        await member.add_roles(role)
        await ctx.send(f"{member.mention} has been assigned the role of {role_name}")
    else:
        await ctx.send("No such role exists")

@bot.command()
@commands.has_role("Project_manager")
async def remove(ctx, member: discord.Member, *, role_name):

    """
    This for removing a specific role
    """

    role = discord.utils.get(ctx.guild.roles, name=role_name)

    if role:
        await member.remove_roles(role)
        await ctx.send(f"The role of {role_name} has been removed from {member.mention}")
    else:
        await ctx.send("No such role exists")


@bot.command()
async def search(ctx, *, question):

    """
    This is for searching something on the internet
    """
    response = await asyncio.to_thread(
        client.chat.completions.create,
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "user",
                "content": question + " The response must be less than 1900 characters"
            }
        ]
    )

    await ctx.send(response.choices[0].message.content)




@bot.command()
async def dm(ctx, *, question):

    """
    This is for sending personal dms 
    """

    response = await asyncio.to_thread(
        client.chat.completions.create,
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "user",
                "content": question + " The respose must be less than 1900 characters "
            }
        ]
    )

    await ctx.author.send(response.choices[0].message.content)



@bot.command()
async def poll(ctx, *, question):

    """
    This is for creating a bug
    """

    embed = discord.Embed(title="New Poll", description=question)
    poll_message = await ctx.send(embed=embed)

@bot.command()
async def showBugs(ctx):

    """
    This is for showing all the bugs
    """
    data = showTable()

    for item in data:
        await ctx.send(f""" 
-------------------------------------
                       
Bug Id: {item.bug_id}
Bug Title: {item.title}
Bug Description: {item.description}
Severity : {item.severity}
Status : {item.status}
Reported By : {item.reported_by}
Reported On : {item.reported_at}

--------------------------------------
""")
        
@bot.command()
async def show_bug_detail(ctx, *, level):

    """
    This is for showing the bug with the specfic severity
    """

    data = showTable()

    for item in data:
        if item.severity == level:
            await ctx.send(f""" 
-------------------------------------
                       
Bug Id: {item.bug_id}
Bug Title: {item.title}
Bug Description: {item.description}
Severity : {item.severity}
Status : {item.status}
Reported By : {item.reported_by}
Reported On : {item.reported_at}

--------------------------------------
""")


@bot.command()
async def new_bug(ctx):

    """
    This is for adding the bug into the database
    """

    await ctx.send("Enter the Bug Id : ")

    def check(message):
        return message.author == ctx.author

    id_msg = await bot.wait_for(
        "message",
        check=check
    )

    bug_id = id_msg.content

    await ctx.send("Enter the Bug title : ")

    title_msg = await bot.wait_for(
        "message",
        check=check
    )

    title = title_msg.content

    await ctx.send("Enter the Bug description : ")

    description_msg = await bot.wait_for(
        "message",
        check=check
    )

    description = description_msg.content

    await ctx.send("Enter the Bug status : ")

    status_msg = await bot.wait_for(
        "message",
        check=check
    )

    status = status_msg.content

    await ctx.send("Enter the Bug Severity : ")

    severity_msg = await bot.wait_for(
        "message",
        check=check
    )

    severity = severity_msg.content

    await ctx.send("Enter the name of the person who reported the bug : ")

    reported_by_msg = await bot.wait_for(
        "message",
        check=check
    )

    reported_by = reported_by_msg.content

    await ctx.send("Enter the date at which this bug was reported : ")

    reported_at_msg = await bot.wait_for(
        "message",
        check=check
    )

    reported_at = reported_at_msg.content

    try: 
        insert_bug(
            bug_id=bug_id,
            title=title,
            description=description,
            status=status,
            severity=severity,
            reported_by=reported_by,
            reported_at=reported_at
        )
        
        await ctx.send("Bug successfully added to the bug report")

    except:
        await ctx.send("You have entered invalid data \n")


@bot.command()
async def bug_resolved(ctx, * , id):
    
    """
    This is for deleting the bug data from the database that has been resolved
    """

    try:
        int_id = int(id)
    except:
        await ctx.send("Please enter a number ")
        return
    
    
    try:
        update_bug(int_id)
        await ctx.send("Bug updated successfully")
    except:
        await ctx.send("Please enter a valid Bug id")


@bot.command()
async def bug_update_status(ctx, id, status):
    
    """
    For updating the bug status
    """


    try:
        int_id = int(id)
    except:
        await ctx.send("Please enter a number")
        return
    
    try:
        update_bug_status(int_id, status)
        await ctx.send("Bug status updated successfully")
    except:
        await ctx.send("Please enter valid information")




@bot.command()
async def assist(ctx, id):

    """
    This is for assissting the individual in solving the bugs
    """

    try:
        int_id = int(id)
    except:
        await ctx.send("Please enter a number")
        return
    
    data = showTable()

    for item in data:
        if item.bug_id ==  int_id:

            prompt = f"""
Act as an expert Software Engineer.
Objective:
I want you to assisst me in resolving this bug.
Instructions:
Recommend me professional and modern techniques that is best for resolving this type of bug.
Give me a step by step guid of resolving this bug after analyzing the bug.

Data:
Bug Id : {item.bug_id},
Bug title : {item.title},
Bug Description : {item.description},
Bug Status : {item.status},
Bug Severity : {item.severity},
Bug Reported by : {item.reported_by},
Bug Reported at : {item.reported_at}
"""
            try:
                response = await asyncio.to_thread(
                    client.chat.completions.create,
                    model="llama-3.1-8b-instant",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt + " The response must be less than 1900 characters"
                        }
                    ]
                )

                await ctx.send(response.choices[0].message.content)

            except:
                await ctx.send("There was an error in generating the response ")

            break



@bot.command()
async def bug_report(ctx):
    """
    This function is for creating professional reports
    """

    data = showTable()

    bug_list = []

    for item in data:
        bug_list.append(
            [item.bug_id, item.title, item.description, item.status, item.severity, item.reported_by, item.reported_at]
        )
        
    prompt = f"""
You are an expert Quality Assurance Engineer and Software Testing Analyst.

Objective:
Analyze the provided bug data and generate a professional software bug report suitable for sharing with a development team, project managers, and stakeholders.

Instructions:
- Carefully examine all provided bug records.
- Identify patterns, recurring issues, and critical problems.
- Summarize the overall state of the software based on the reported bugs.
- Highlight high-priority and critical bugs that require immediate attention.
- Provide useful insights that can help the development team prioritize fixes.
- Do not invent any information that is not present in the provided data.
- Maintain a professional and structured reporting style.


The report should contain the following sections:

1. Executive Summary
   - Provide a brief overview of the current bug situation.
   - Mention the total number of reported issues and overall severity trends.

2. Bug Analysis
   - Analyze bugs individually.
   - Mention:
     - Bug ID
     - Title
     - Description
     - Severity
     - Current Status
     - Reported By
     - Reported Date

3. Severity Analysis
   - Categorize bugs based on severity:
     - Critical
     - High
     - Medium
     - Low
   - Explain which categories require immediate attention.

4. Status Overview
   - Analyze the distribution of bugs:
     - Open
     - In Progress
     - Resolved
     - Closed

5. Key Findings and Recommendations
   - Identify important observations.
   - Suggest possible actions for improving software quality.

6. Conclusion
   - Provide a concise summary of the current quality status.

Formatting Requirements:
- The output should only contain the bug report.
- Do not include explanations about your role or the instructions.
- Write the report in clean HTML format.
- Use proper HTML structure with headings, paragraphs, tables, and lists where appropriate.
- Make the report visually professional and suitable for conversion into a PDF.
- Also perform some styling through css it must be looking professional
- Style the background and everything in such a manner that it may look as if a designer has created it


Bug Data:
{bug_list}
"""
    
    try:

        response = gemini_client.models.generate_content(
            model="gemini-3.1-flash-lite",
            contents=prompt
        )


    except Exception as e:
        await ctx.send("There was an error while creating the pdf")
        
        return

    try:
        await create_report(response.text)

        await ctx.send(
            "Here is the bug report:",
            file=File("bug_report.pdf")
        )


    except Exception as e:
        await ctx.send("There was an error while creating the pdf")
        

@bot.command()
async def send_email(ctx, mail, name, subject, sent_by, *, description):

    """
    Theis is for sending email
    """

    prompt=f"""
Act as an expert copywriter

Objective:
I want you to write a professional concise but impactful email to {name}.
The subject of the email should be {subject}.
The description of the email is {description}.

Output: (Strict)
The output should only be the email without any extra information.
The email should be ended with.
Sincerely,
{sent_by}
"""

    try:
        response = await asyncio.to_thread(
            client.chat.completions.create,
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "user",
                    "content" : prompt
            }
            ]
        )

        write_email(mail, subject, response.choices[0].message.content)

        await ctx.send("Email send successfully")
    except Exception as e:
        await ctx.send("There was a problem while sending the email")
        await ctx.send(e)





bot.run(token, log_handler=handler, log_level=logging.DEBUG)


