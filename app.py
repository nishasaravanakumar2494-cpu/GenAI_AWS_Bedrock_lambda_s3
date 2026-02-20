import boto3
import botocore.config
import json
import datetime

def blog_generate_usingbedrock(blogtopic: str) -> str:
    body = {
        "inputText": f"Write a 50-word blog about {blogtopic}",
        "textGenerationConfig": {
            "maxTokenCount": 100,
            "temperature": 0.5,
            "topP": 0.9
        }
    }

    try:
        bedrock = boto3.client(
            "bedrock-runtime",
            region_name="us-east-1",
            config=botocore.config.Config(read_timeout=300, retries={'max_attempts': 3})
        )

        response = bedrock.invoke_model(
            body=json.dumps(body),
            modelId="meta.llama3-1-8b-instruct-v1:0"
        )

        response_content = response['body'].read()
        response_data = json.loads(response_content)
        print(response_data)

        blog_details = response_data['outputText']   # <-- correct field
        return blog_details

    except Exception as e:
        print(f"Error generating the blog : {e}")
        return ""

def save_blog_details_s3(s3_key, s3_bucket, generate_blog):
    s3 = boto3.client('s3')
    try:
        s3.put_object(Bucket=s3_bucket, Key=s3_key, Body=generate_blog)  # <-- Key not key
        print("Blog saved to S3")
    except Exception as e:
        print(f"Error while saving the blog to S3: {e}")

def lambda_handler(event, context):
    event = json.loads(event['body'])
    blogtopic = event['blog_topic']
    generate_blog = blog_generate_usingbedrock(blogtopic=blogtopic)

    if generate_blog:
        current_time = datetime.datetime.now().strftime('%H%M%S')
        s3_key = f"blog-output/{current_time}.txt"
        s3_bucket = 'awsbedrockcoursefirstblog'
        save_blog_details_s3(s3_key, s3_bucket, generate_blog)
    else:
        print("No blog is generated")

    return {
        'statusCode': 200,
        'body': json.dumps('Blog Generation is completed from Lambda!')
    }
