import re
from rest_framework import serializers
from .models import Produto, Pedido

class ProdutoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produto
        fields = '__all__'

class ItemSerializer(serializers.Serializer):
    produto_id = serializers.IntegerField(min_value=1)
    quantidade = serializers.IntegerField(min_value=1, max_value=99)

class QuantidadeSerializer(serializers.Serializer):
    quantidade = serializers.IntegerField(min_value=1, max_value=99)

class FinalizacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pedido
        fields = ['nome','cpf','email','telefone','cep','endereco','numero','bairro','cidade','uf','complemento','pagamento']
        extra_kwargs = {'cpf': {'max_length': 14}, 'cep': {'max_length': 9}}

    def validate_cpf(self, value):
        if not re.fullmatch(r'\d{11}|\d{3}\.\d{3}\.\d{3}-\d{2}', value):
            raise serializers.ValidationError('Formato de CPF inválido.')
        cpf = re.sub(r'\D', '', value)
        if len(set(cpf)) == 1:
            raise serializers.ValidationError('CPF inválido.')
        for n in (9, 10):
            resto = sum(int(cpf[i]) * (n + 1 - i) for i in range(n)) % 11
            if int(cpf[n]) != (0 if resto < 2 else 11 - resto):
                raise serializers.ValidationError('CPF inválido.')
        return cpf

    def validate_cep(self, value):
        if not re.fullmatch(r'\d{5}-?\d{3}', value):
            raise serializers.ValidationError('CEP inválido.')
        return value.replace('-', '')

    def validate_telefone(self, value):
        if not re.fullmatch(r'[0-9 ()+-]+', value) or len(re.sub(r'\D','',value)) not in (10,11):
            raise serializers.ValidationError('Informe DDD e telefone válido.')
        return value

    def validate_uf(self, value):
        value = value.upper()
        if value not in 'AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split():
            raise serializers.ValidationError('UF inválida.')
        return value
