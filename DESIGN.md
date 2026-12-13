
**User Story**

As a student new to NYC’s housing market, I wanted to see a building's history: violations, housing court litigation, pest history, etc, in one place, so that I can avoid unknowingly signing a lease on an unsafe apartment. 

**Design**

Unlisted uses a multiagent workflow to look into NYC apartments and buildings based on a user's provided question/ input. A user can provide their address to get a full rundown of the building or ask a tailored question about a specific issue. If the agent is unable to answer the question (not a NYC address, multiple of the same address in the city), it may tell the user it can’t or ask a clarifying question. When run successfully, it returns a main dashboard answering the users question including when 311 complaints were filed, number of noise complaints, information on the ownership entity, and more. 

To start, the router agent figures out the address from the user's input and the specific area of interest(noise, ownership, etc) if provided. Then, the address is standardized using NYC GeoSearch which will retrieve the unique building and property identifiers.   

The four main areas Unlisted focuses on are housing, neighborhood, ownership, and external news. If the user asks a detailed question, the router will determine which focus area to prioritize. When a user asks a broad question (just giving an address), a comprehensive search is run. This is done by multiple researchers running in parallel to minimize latency. Additionally, the external news research uses information received from the ownership information from legal records to search for any public implications that may have occurred over the years.  

The agent has READ access to NYC public datasets using the Socrata API, Tavily for the news research, and Google Maps for Street View imagery. The agents' writing capabilities are limited specifically to generating reports, analyzing findings, and creating visualizations.

A few of the visualizations present in the dashboard use calculated statistics which I used Python for. After the researchers find information, the generator produces an investigation report which is passed to a critic agent. This critic agent checks if the claims are backed up by the evidence we got and can request a modification if not. 

**Evaluation**

To evaluate Unlisted, I would start by creating a dataset of residential properties across the five boroughs. I would ensure these properties have a wide array of housing conditions, violations, and ownership structures. I would create questions based on the concerns future renters may have. These questions could be related to the topics of past pest infestations, lack of heat, noise complaints in the neighborhood, and ownership issues. 

I would specifically evaluate if the agent is correctly identifying the property, selecting the correct tools, gathering the correct information, and providing accurate metrics (compare it back to the NYC data records). I would also test some edge cases like incorrect zip codes, missing addresses, nonresidential buildings, and fake addresses.

During my development process, I tested a wide variety of inputs from comprehensive to targeted and compared the results Unlisted provided with those in records. I also checked the sources Unlisted was citing to double check accuracy. I also tested the critic using 6 incorrect reports, all of which were rejected, to ensure it was working adequately. Further evaluation would be needed using many reports to identify the critics full feasibility and restrictiveness. 

**Token Cost**

Unlisted is using Gemini Flash-Lite through LiteLLM. To calculate Token costs, I based it off of one comprehensive run. During this run, the agent used 65,682 input tokens and 3,656 output tokens. That is approximately $0.029 per query assuming an estimated rate of $0.30 per million input tokens and $2.50 per million output tokens. 

The targeted researchers likely cost less due to less research tools needed and less evidence used that is passed on to the generator and critic. Additionally, the costs may increase if the critic identifies issues that require the generator to modify the report as this will then lead to more LLM calls.  

**Metrics**

If I scaled up Unlisted to many users, I would focus on tracking completion rates, response times, API failure rates, accuracy, and the average token cost for each run. Additionally, to ensure accuracy with final summarized reports, I would track the approval and revision rates for critic along with the number of incorrect claims/ how often these claims are presented. By tracking these metrics, I would identify potential bottlenecks and improve the reliability of the agent while aiming to keep costs low.  

**Risks**

I was least confident about the run time of each query because I used a lot of external APIs and all of them are used for a comprehensive run. In earlier iterations, some runs were taking over two minutes to complete. To mitigate this, I parallelized independent research tasks and made tool selection more descriptive. By doing this, I reduced my runtime significantly to approximately 29 seconds.

Another issue was the accuracy of the data in the report. During testing, the LLM made a few unsupported claims that the data didn’t back up. To fix this, I double checked calculations, implemented critic, and added guardrails that separate out reported complaints and verified violations. 

Additionally, external news researcher was a bit difficult to implement as many of the results popping up for an address were related to rental listings, from unreliable sources, or unrelated legal processings. I mitigated this issue by filtering search results, prioritizing known news sources, and tying back properties to known owners. This drastically improved the accuracy of results. 


