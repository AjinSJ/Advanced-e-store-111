from django import forms
from .models import Order

class OrderCreateForm(forms.ModelForm):
    SAME_AS_SHIPPING = 'same'
    DIFFERENT_BILLING = 'different'
    
    BILLING_ADDRESS_CHOICES = [
        (SAME_AS_SHIPPING, 'Same as shipping address'),
        (DIFFERENT_BILLING, 'Different billing address'),
    ]
    
    billing_address_option = forms.ChoiceField(
        choices=BILLING_ADDRESS_CHOICES,
        widget=forms.RadioSelect,
        initial=SAME_AS_SHIPPING
    )
    
    class Meta:
        model = Order
        fields = [
            'shipping_address', 
            'billing_address', 
            'payment_method',
            'notes'
        ]
        widgets = {
            'shipping_address': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter your complete shipping address'}),
            'billing_address': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Enter your complete billing address'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Any special instructions or notes...'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['billing_address'].required = False
    
    def clean(self):
        cleaned_data = super().clean()
        billing_option = cleaned_data.get('billing_address_option')
        billing_address = cleaned_data.get('billing_address')
        
        if billing_option == self.DIFFERENT_BILLING and not billing_address:
            raise forms.ValidationError({
                'billing_address': 'Please provide billing address when selecting different billing address.'
            })
        
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        
        if self.cleaned_data['billing_address_option'] == self.SAME_AS_SHIPPING:
            instance.billing_address = self.cleaned_data['shipping_address']
        
        if commit:
            instance.save()
        
        return instance