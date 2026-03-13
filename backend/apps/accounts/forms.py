from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth import get_user_model

Utilisateur = get_user_model()


class FormulaireInscriptionUtilisateur(UserCreationForm):
    """
    Formulaire d'inscription pour les templates Django
    """
    email = forms.EmailField(required=True, label="Adresse email")
    first_name = forms.CharField(required=True, label="Prénom")
    last_name = forms.CharField(required=True, label="Nom")
    type_utilisateur = forms.ChoiceField(
        choices=Utilisateur.Types.choices,
        required=True,
        label="Type d'utilisateur"
    )

    # AJOUT DU CHAMP BIOGRAPHIE
    bio = forms.CharField(
        required=False,
        label="Biographie",
        widget=forms.Textarea(attrs={
            'rows': 4,
            'class': 'form-control',
            'placeholder': 'Parlez un peu de vous, vos compétences, votre parcours...'
        })
    )

    class Meta:
        model = Utilisateur
        fields = ('username', 'email', 'first_name', 'last_name',
                  'type_utilisateur', 'telephone', 'bio', 'avatar',  # 'bio' ajouté ici
                  'password1', 'password2')

        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'type_utilisateur': forms.Select(attrs={'class': 'form-select'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ajouter des classes aux champs de mot de passe
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})

    def save(self, commit=True):
        utilisateur = super().save(commit=False)
        utilisateur.email = self.cleaned_data['email']
        utilisateur.first_name = self.cleaned_data['first_name']
        utilisateur.last_name = self.cleaned_data['last_name']
        utilisateur.bio = self.cleaned_data.get('bio', '')  # Sauvegarde de la bio

        if commit:
            utilisateur.save()
        return utilisateur


class FormulaireProfilUtilisateur(UserChangeForm):
    """
    Formulaire de modification de profil pour les templates Django
    """
    password = None  # Cache le champ mot de passe

    class Meta:
        model = Utilisateur
        fields = ('username', 'email', 'first_name', 'last_name',
                  'telephone', 'avatar', 'bio')  # 'bio' déjà présent
        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'class': 'form-control',
                'placeholder': 'Parlez un peu de vous, vos compétences, votre parcours...'
            }),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
        }