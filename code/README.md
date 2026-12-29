# ReviewDesk · Python 3.13

[English walkthrough](../README.md) · [Guia em português](../README.pt-BR.md)

The console template already includes both functions and uses the Lambda runtime SDK (boto3). Edit worker.py or reviewer.py only if customizing the lab. From the repository root, run the following to rebuild the template locally with Python 3.9+ and the standard library. The command makes no AWS calls.

O template já inclui as funções e usa o boto3 do runtime. Para personalizar o lab, edite os arquivos Python e execute o comando abaixo na raiz do repositório com Python 3.9 ou superior. A geração local usa a biblioteca padrão e não chama a AWS.

```sh
python3 code/build.py
```

Use synthetic inputs only. Restrict invoke access to the reviewer. The worker expects a trusted workflow. SendTaskSuccess uses Resource * because the operation authorizes by task token. Never grant the reviewer role to an end user.

Use dados fictícios. Restrinja a invocação da função de revisão e permita que apenas o fluxo confiável invoque a worker. SendTaskSuccess usa Resource * e depende do token da tarefa. Não conceda o papel da função ao usuário final.
