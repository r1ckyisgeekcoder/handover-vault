# Handover Vault

Handover Vault is an AWS CodeQuest project for college clubs. When seniors graduate, the next team may inherit an event schedule and still have no idea who approved the venue or why registration ran late. We’re designing a private, searchable handbook where outgoing members can record those details and incoming members can find them when planning the next event.

## How a handover works

1. **Leave a handover.** An outgoing lead saves a checklist or a short note covering what happened, what to do next time, and why. They tag it with the event and choose which roles can read it.
2. **Ask the vault.** An incoming member asks a question in plain English. The app will search the notes their role can access and link each answer to the original passage.
3. **Fill a gap.** If the available notes don’t answer the question, the app will say so. The team can ask the outgoing lead and record the missing detail for future members.

## Example

After a fictional Build Day, the logistics lead writes, “Two registration queues shared one laptop, so volunteers had to take turns checking people in. Bring one laptop per queue next year.”

Months later, a volunteer asks, “What equipment should we arrange for registration?” The planned demo will show **one laptop per queue** and link to the Build Day note explaining why.

## Planned implementation

The prototype will use Python and Streamlit for two screens, **Leave a Handover** and **Ask the Vault**. Amazon Cognito will handle sign-in. API Gateway and AWS Lambda will handle requests and check the member’s role before retrieving documents. Amazon S3 will store the notes, and DynamoDB will track event tags and access rules. Search will return source passages directly, with Amazon Bedrock available as an optional layer for summarizing them.

The hackathon demo will use fictional club records.
