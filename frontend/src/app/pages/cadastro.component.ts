import { Component, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { HttpErrorResponse } from '@angular/common/http';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-cadastro',
  standalone: true,
  imports: [FormsModule, RouterLink],
  template: `
    <form class="form card" (ngSubmit)="cadastrar()">
      <h2>Cadastro</h2>
      <label>Nome <input type="text" name="nome" [(ngModel)]="nome" minlength="2" required></label>
      <label>Telefone (com DDD) <input type="tel" name="telefone" [(ngModel)]="telefone" placeholder="(11) 99999-9999" required></label>
      <label>Senha (mín. 6 caracteres) <input type="password" name="senha" [(ngModel)]="senha" minlength="6" required></label>
      @if (erro) { <p class="erro">{{ erro }}</p> }
      <button type="submit" [disabled]="carregando">Cadastrar</button>
      <a routerLink="/login">Já tenho conta</a>
    </form>
  `,
})
export class CadastroComponent {
  private auth = inject(AuthService);
  private router = inject(Router);
  nome = '';
  telefone = '';
  senha = '';
  erro = '';
  carregando = false;

  cadastrar() {
    this.erro = '';
    this.carregando = true;
    this.auth.cadastrar(this.nome, this.telefone, this.senha).subscribe({
      next: () => this.router.navigate(['/login']),
      error: (e: HttpErrorResponse) => {
        this.carregando = false;
        this.erro = typeof e.error?.detail === 'string' ? e.error.detail : 'Dados inválidos. Verifique os campos.';
      },
    });
  }
}
