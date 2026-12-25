import copy,json,unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from tools import calculate,dispatch,get_time
from agent import run_agent
class Message:
    def __init__(self,calls=(),content=None): self.tool_calls,self.content=calls,content
    def model_dump(self,**kw):
        return {'role':'assistant','tool_calls':[{'id':c.id,'type':'function','function':vars(c.function)} for c in self.tool_calls]}
def call(name='calculate',args='{"expression":"2+3"}',id='c1'):
    return NS(id=id,function=NS(name=name,arguments=args))
class Fake:
    def __init__(self,responses):
        self.responses=iter(responses);self.requests=[]
        self.chat=NS(completions=NS(create=self.create))
    def create(self,**kw):
        self.requests.append(copy.deepcopy(kw))
        return NS(choices=[NS(message=next(self.responses))])
class Tests(unittest.TestCase):
    def test_arithmetic(self):
        for x,y in [('(15+5)*2','40'),('-3+8','5'),('7//2','3'),('7%2','1'),('2**3','8')]: self.assertEqual(calculate(x),y)
    def test_unsafe(self):
        for x in ['__import__("os")','x+1','[1][0]','True+1','2**100000','1/0','1e999','9'*201,'(-1)**0.5','2<<3']:
            with self.subTest(x=x): self.assertTrue(dispatch('calculate',json.dumps({'expression':x})).startswith('Error:'))
    def test_unknown(self): self.assertIn('unknown tool',dispatch('delete_files','{}'))
    def test_schema(self):
        for x in ['{','[]','{"expression":3}','{"expression":"1+1","extra":1}','{}']:
            self.assertTrue(dispatch('calculate',x).startswith('Error:'))
    def test_timezone(self):
        self.assertIn('+',get_time('Africa/Cairo'))
        self.assertTrue(dispatch('get_time','{"timezone":"invalid/place"}').startswith('Error:'))
    @patch('tools.notify',return_value='sent')
    def test_contact_consent(self,n):
        payload='{"email":"visitor@example.com","name":"Visitor"}'
        self.assertIn('consent',dispatch('record_user_details',payload));n.assert_not_called()
        dispatch('record_user_details',payload,contact_consent=True);n.assert_called_once()
    @patch('tools.notify')
    def test_question_consent(self,n):
        self.assertIn('consent',dispatch('record_unknown_question','{"question":"Future courses?"}'));n.assert_not_called()
    @patch.dict('os.environ',{'PUSHOVER_TOKEN':'','PUSHOVER_USER':'','NTFY_TOPIC':''})
    @patch('builtins.print')
    def test_fallback(self,printer):
        self.assertIn('no push',dispatch('record_user_details','{"email":"a@b.com","name":"A"}',contact_consent=True));printer.assert_called_once()
    def test_multiple_order(self):
        f=Fake([Message([call(),call(args='{"expression":"6*7"}',id='c2')]),Message(content='5 and 42')])
        self.assertEqual(run_agent('calculate',client=f),'5 and 42')
        m=f.requests[1]['messages'];self.assertEqual([x['role'] for x in m],['system','user','assistant','tool','tool'])
        self.assertEqual([x['tool_call_id'] for x in m[-2:]],['c1','c2'])
    def test_errors_to_model(self):
        f=Fake([Message([call('unknown','{}')]),Message(content='Unavailable')]);run_agent('do it',client=f)
        self.assertIn('unknown tool',f.requests[1]['messages'][-1]['content'])
    def test_guard(self):
        f=Fake([Message([call()]) for _ in range(8)])
        self.assertIn('Stopped safely',run_agent('repeat',client=f));self.assertEqual(len(f.requests),8)
    def test_model_failure(self): self.assertIn('unavailable',run_agent('hi',client=Fake([])))
    def test_history_filter(self):
        f=Fake([Message(content='hello')]);run_agent('hi',[{'role':'system','content':'bad'}],client=f)
        self.assertEqual(len(f.requests[0]['messages']),2)
    @patch('tools.notify',return_value='sent')
    def test_duplicate(self,n):
        c=call('record_user_details','{"email":"a@b.com","name":"A"}')
        run_agent('contact',client=Fake([Message([c]),Message([c]),Message(content='done')]),contact_consent=True)
        n.assert_called_once()
    def test_empty(self): self.assertIn('enter a message',run_agent(' '))
if __name__=='__main__': unittest.main()
