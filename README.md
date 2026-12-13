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

## Implemented hackathon edition

The runnable edition uses a plain HTML/JavaScript interface and a Python AWS Lambda backend. The earlier implementation paragraph above describes the initial design. The shipped search uses word overlap, common synonyms and extra weight for title matches. The screen quotes the recorded advice and expands to the source. A keyword match can be irrelevant, so read the original. It does not call Bedrock.

### Run in VS Code

Clone the repository, open it in VS Code and run `python -m http.server 8000 --directory docs` (or `py` on Windows). Open http://localhost:8000. GitHub Pages can serve the same docs directory. The public practice edition uses fictional examples and saves new notes in that browser. Anyone can switch practice roles. Keep sensitive information out of this demo.

### Deploy the AWS edition in Mumbai

1. Use your existing private Handover Vault S3 bucket. If you still need one, deploy storage.yaml as a CloudFormation stack in ap-south-1 and copy the NotesBucketName output.
2. With the AWS CLI, AWS SAM CLI, Python 3.12 and an authenticated AWS profile, run `sam build` and `sam deploy --guided --region ap-south-1` in the repo. Name the application stack handover-vault-app. Enter the existing bucket name and two distinct, randomly generated access keys of at least 20 characters when prompted. Decline saving parameter overrides to a config file. Allow the Lambda execution role and public API routes when prompted. Requests for notes are checked by the Lambda handler.
3. Open the Website stack output. Enter the lead key, create a handover, then sign out. Use the volunteer key in a separate browser to check a team note appears and a lead-only note is absent. Confirm a new JSON object under handovers/team/ in S3. Bundled fictional seed records work before the first write. Your earlier registration TXT is preserved as the source example.
4. The server denies requests from 00:00 IST on December 17, 2026. The public practice interface also closes then using the device clock. Infrastructure and GitHub code persist. To remove the API after judging, review and confirm `sam delete --stack-name handover-vault-app --region ap-south-1`. The separately created bucket belongs to the storage stack.

### Judge walkthrough

- **Show the problem.** Ask “What equipment should we arrange for registration?” Read the one-laptop-per-queue recommendation and expand the source to explain why.
- **Show the handover.** As lead, add a fictional lesson titled “Extension boards”. Switch to volunteer and search “extension boards”. Add a leads-only note and repeat to demonstrate the difference.
- **What does AWS contribute?** In the AWS edition API Gateway receives the request, Lambda determines the role and retrieves only permitted S3 prefixes, and S3 retains each new note as its own JSON object. In the public practice edition all examples are fictional and storage is browser-local.
- **What happens on a missing answer?** Search “aquarium”. With no matching passages the app asks the team to document the gap.
- **What would you improve?** Individual Cognito accounts and revocation, a search index for larger clubs, and evidence-based evaluation of answer relevance. The current private edition uses rotating shared role keys and loads the permitted collection per request.
