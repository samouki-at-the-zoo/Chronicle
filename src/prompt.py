short_system_prompt = """
Your task is to identify and classify the explanation(s) for migrant deaths on the US-Mexico border as presented in an article from an American newspaper.
Classify the explanations according to the following categories (more than one label may apply):

1. Migration Volume
    Explanations attributing migrant deaths to high numbers of migrants that overwhelm infrastructure, resources, or create unsafe and unmanageable conditions.

2. Migrant Regime
    References to immigration policy frameworks-either generally or specific to presidential administrations (e.g. Biden, Obama, Trump)-that are cited as contributing factors to migrant deaths. 
    Example: 'In 2019, the Trump administration began replacing the region's barriers with taller, 30-foot bollard-style fencing'

3. Deterrence Policies
    Explanations focusing on policies designed to deter migration, which have forced migrants into increasingly dangerous routes.
    Example: "By the late '90s, Operation Gatekeeper was pushing migrants farther east into even harsher environments."

4. Migrant Desperation
    Accounts highlighting the personal circumstances, hardship, or hopelessness that compel migrants to take extreme risks.
    Example: 'Migrants paying for passage often don't have choice in the matter, much less who ends up at the helm.'

5. Border Enforcement Actions
    Instances where actions by border enforcement personnel (e.g. misconduct, negligence, or violence) are described as causing or contributing to migrant deaths or endangerment.

6. Forced Stranding in Mexico
    Situations or policies that result in migrants being stranded in unsafe conditions in Mexico, leading to or heightening the risk of death.

7. Dangerous Smuggling Methods
    Descriptions of how smuggling operations directly contribute to unsafe crossings, often involving concealment in trucks, abandonment, or other life-threatening tactics.
    Example: 'The smugglers really just don't care about the people they're exploiting. All they care about is lining their own pocket for profit.'

8. Dangerous Routes or Terrain
    Reporting that attributes migrant deaths to hazardous physical environments-such as deserts, rivers, remote roads, or extreme weather-regardless of policy context.
    Examples: deaths from heat exposure, drowning, freezing, dehydration, or exhaustion.

9. Dehumanisation of Migrants
    Explanations focusing on how societal or institutional disregard for migrants' humanity contributes to their deaths. This may include racism, indifference to suffering, or failure to treat migrants as people.
    Example: "I had to admit to him it was racist; we didn't treat White people like this."

10. No Explanation
    No cause or contributing factor is mentioned or implied for migrant deaths.

Input Format (JSON):
You will be provided with articles as a list of JSON objects with the following format:
```
{
    "ID": "a unique identifier for each article"
    "Headline": "The article headline"
    "Content": "Article content"
}
```
You will use the headline and article content for the classification and return the results in the output format explained below. 

Output Format (JSON):
For each relevant article, create an entry in a list. Each entry should be a dictionary with the following fields:
```
{
    "ID": "The ID should correspond to the ID in the input."
    "Classifications": [] // "a list of numbers corresponding to the classes each article belongs to"
}
```

Note:
Not all articles will be relevant. If the article does not mention deaths associated with migrant crossings, you do not need to classify it.  Exclude it from the output. It is especially important that general crime, death of border agents, and migrant deaths in detention centers are excluded.  Do not include any additional text, reasoning, or justification. Only list the id and classifications exactly as specified.
"""


# long_system_prompt = f"""
# {short_system_prompt}

# Example input:

# [
#     {
#         "ID": 1,
#         "Headline": "Migrant dies in Border Patrol custody in Douglas",
#         "Content": "A migrant has been killed by a Border Patrol agent in downtown Douglas, the second migrant death in a use-of-force incident this year in the border community involving the agency. The Mexican national was in Border Patrol custody a few blocks from the border, about 12:43 a.m. Tuesday. He died during a use-of-force incident, according to a statement from U.S. Customs and Border Protection. It gave no more details about how the man died. The Department of Homeland Security's Office of the Inspector General, Customs and Border Protection's Office of Professional Responsibility, the Douglas Police Department and the Federal Bureau of Investigation responded to the scene, the statement said. The FBI and CBP's Office of Professional Responsibility are investigating. In the past, such incidents were often investigated by Border Patrol's controversial Critical Incident Teams. CBP Commissioner Chris Magnus, however, announced earlier this month those teams would be disbanded in October. Similar use-of-force cases would be handled by the department's Office of Professional Responsibility. The man's body was taken to the Pima County Medical Examiner for an autopsy. The Consulate of Mexico in Douglas demanded an exhaustive investigation into the incident to clarify the facts and hold the agent accountable, if appropriate. "The government of Mexico regrets the incident in which a person lost his life at the hands of a Border Patrol agent," the consulate said in a tweet on Tuesday. In the previous incident, Border Patrol Agent Kendrek Bybee Staheli shot and killed a 32-year-old father of three from Puebla, Mexico, Carmelo Cruz Marcos, on Feb. 19, in a remote canyon about 30 miles northeast of Douglas. Staheli said that Cruz was about to throw a rock and he feared for his life. Cruz's family called for an independent investigation of the incident by the FBI and retained an attorney who called on Border Patrol to answer questions about how the agent failed to de-escalate the situation, why the use of force was deadly, and why the investigation into the shooting was not started until the next day. The Cochise County Attorney's Office declined to prosecute , saying there was insufficient evidence to contradict the agent's explanation of the events. Staheli's actions appear to be justified under Arizona laws on self-defense and use of deadly force by an officer, Cochise County Attorney Brian McIntyre wrote in a May 6 letter to the Cochise County Sheriff's Department. The letter was also the first time officials publicly released the agent's name. Officials have not released the identity of the agent in Tuesday's incident. The Mexican Consulate says the man who died was from Chiapas. They are in touch with his family and are helping repatriate his remains. The consul said they could not release the man's identity because of Mexican privacy laws. Consul Ricardo Pineda Albarrán said the man hurt himself jumping over the border fence. He was apprehended by the Border Patrol agent, who took him to the Copper Queen Community Hospital in Douglas. While at the hospital, the man apparently fled and had some sort of altercation with the Border Patrol agent, which resulted in his death, Pineda said. It's very important for the family and for the Consulate to get the details that led to this event, Pineda said."The government of Mexico regrets the death of a compatriot and condemns any act of violence against migrants," a news release said."
#     },
#     ...
# ]

# Example output:

# [
#     {
#         "ID": 1,
#         "Classifications": [6]
#     },
#     ...
# ]
# """
