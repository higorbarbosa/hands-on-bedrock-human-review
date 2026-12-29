from pathlib import Path
import json
root = Path(__file__).resolve().parent.parent
resources = {}
def add(name, kind, **props):
    resources[name] = {'Type':'AWS::'+kind,'Properties':props}
def ref(n): return {'Ref':n}
def arn(n): return {'Fn::GetAtt':[n,'Arn']}
def allow(actions, res):
    return dict(Effect='Allow',Action=actions.split(),Resource=res)
def role(n,service,*rules):
    trust=dict(Effect='Allow',Principal={'Service':service+'.amazonaws.com'},Action='sts:AssumeRole')
    add(n,'IAM::Role',AssumeRolePolicyDocument=dict(Version='2012-10-17',Statement=[trust]),
        Policies=[dict(PolicyName='Lab',PolicyDocument=dict(Version='2012-10-17',Statement=rules))])
add('Cases','DynamoDB::Table',BillingMode='PAY_PER_REQUEST',KeySchema=[dict(AttributeName='id',KeyType='HASH')],
    AttributeDefinitions=[dict(AttributeName='id',AttributeType='S')])
add('Alerts','SNS::Topic')
for name in ['Worker','Reviewer']:
    fn='reviewdesk-'+name.lower()
    group=name+'Logs'
    add(group,'Logs::LogGroup',LogGroupName='/aws/lambda/'+fn,RetentionInDays=1)
    rules=[allow('logs:CreateLogStream logs:PutLogEvents',arn(group))]
    env={'TABLE':ref('Cases')}
    if name=='Worker':
        env['TOPIC']=ref('Alerts')
        rules.extend([allow('dynamodb:PutItem dynamodb:UpdateItem',arn('Cases')),allow('sns:Publish',ref('Alerts')),
                      allow('bedrock:InvokeModel','arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-lite-v1:0')])
    else:
        rules.extend([allow('dynamodb:GetItem',arn('Cases')),allow('states:SendTaskSuccess','*')])
    role(name+'Role','lambda',*rules)
    add(name,'Lambda::Function',FunctionName=fn,Role=arn(name+'Role'),Runtime='python3.13',
        Handler='index.handler',Timeout=40,MemorySize=256,Environment={'Variables':env},
        Code={'ZipFile':(root/'code'/(name.lower()+'.py')).read_text()})
role('WorkflowRole','states',allow('lambda:InvokeFunction',arn('Worker')))
template=dict(AWSTemplateFormatVersion='2010-09-09',Resources=resources,
              Outputs={'WorkflowRole':{'Value':arn('WorkflowRole')}})
(root/'reviewdesk.json').write_text(json.dumps(template,indent=2)+'\n')
