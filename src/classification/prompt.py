SYSTEM_PROMPT = """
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
