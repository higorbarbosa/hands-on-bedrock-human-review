"""Operators invoke this Lambda through IAM. No public HTTP endpoint."""
import json
import os
import boto3
from botocore.exceptions import ClientError

db = boto3.resource('dynamodb').Table(os.environ['TABLE'])
sf = boto3.client('stepfunctions')


def handler(event, context):
    case = db.get_item(Key={'id': event['id']}, ConsistentRead=True).get('Item')
    if not case:
        return {'error': 'NOT_FOUND'}
    action = event.get('action', 'VIEW')
    if action == 'VIEW':
        return {k: v for k, v in case.items() if k in
                ('id', 'status', 'verified', 'reason', 'summary', 'cents', 'outcome')}
    if case['status'] != 'PENDING':
        return {'error': 'NOT_PENDING', 'status': case['status']}
    comment = event.get('comment', '')
    if action not in ('APPROVED', 'REJECTED') or not isinstance(comment, str) or not 1 <= len(comment.strip()) <= 200:
        return {'error': 'Provide APPROVED or REJECTED and a short comment'}
    try:
        sf.send_task_success(taskToken=case['taskToken'],
            output=json.dumps({'decision': action, 'comment': comment.strip(),
                               'reviewRequest': context.aws_request_id}))
    except ClientError as exc:
        if exc.response['Error']['Code'] in ('TaskTimedOut', 'InvalidToken', 'TaskDoesNotExist'):
            return {'error': 'CALLBACK_CLOSED'}
        raise
    return {'id': event['id'], 'callback': 'ACCEPTED', 'decision': action}
