from datetime import datetime
from typing import List, Optional
from sqlalchemy import (
    Integer, String, Text, Boolean, Enum, DateTime,
    ForeignKey, Table, Column
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base
import enum


class NivelDificuldade(str, enum.Enum):
    FACIL = "facil"
    MEDIO = "medio"
    DIFICIL = "dificil"


class AreaConhecimento(str, enum.Enum):
    ETICA_OAB = "Ética e Estatuto da OAB"
    FILOSOFIA_DIREITO = "Filosofia do Direito"
    DIREITO_CONSTITUCIONAL = "Direito Constitucional"
    DIREITOS_HUMANOS = "Direitos Humanos"
    DIREITO_ELEITORAL = "Direito Eleitoral"
    DIREITO_INTERNACIONAL = "Direito Internacional"
    DIREITO_FINANCEIRO = "Direito Financeiro"
    DIREITO_TRIBUTARIO = "Direito Tributário"
    DIREITO_ADMINISTRATIVO = "Direito Administrativo"
    DIREITO_AMBIENTAL = "Direito Ambiental"
    DIREITO_CIVIL = "Direito Civil"
    ECA = "Direito da Criança e do Adolescente"
    DIREITO_CONSUMIDOR = "Direito do Consumidor"
    DIREITO_EMPRESARIAL = "Direito Empresarial"
    DIREITO_PROCESSUAL_CIVIL = "Direito Processual Civil"
    DIREITO_PENAL = "Direito Penal"
    DIREITO_PROCESSUAL_PENAL = "Direito Processual Penal"
    DIREITO_PREVIDENCIARIO = "Direito Previdenciário"
    DIREITO_TRABALHO = "Direito do Trabalho"
    DIREITO_PROCESSUAL_TRABALHO = "Direito Processual do Trabalho"


# Tabela de associação Questao <-> Topico
questao_topico = Table(
    "questao_topico",
    Base.metadata,
    Column("questao_id", Integer, ForeignKey("questoes.id"), primary_key=True),
    Column("topico_id", Integer, ForeignKey("topicos.id"), primary_key=True),
)


class Topico(Base):
    __tablename__ = "topicos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    area: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    descricao: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    questoes: Mapped[List["Questao"]] = relationship(
        "Questao", secondary=questao_topico, back_populates="topicos"
    )

    def __repr__(self):
        return f"<Topico {self.nome}>"


class Questao(Base):
    __tablename__ = "questoes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    enunciado: Mapped[str] = mapped_column(Text, nullable=False)
    vinheta: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    area: Mapped[AreaConhecimento] = mapped_column(
        Enum(
            AreaConhecimento,
            name="area_conhecimento",
            native_enum=False,
            length=100,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=AreaConhecimento.ETICA_OAB,
        nullable=False,
    )
    nivel: Mapped[NivelDificuldade] = mapped_column(
        Enum(
            NivelDificuldade,
            name="nivel_dificuldade",
            native_enum=False,
            length=20,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=NivelDificuldade.MEDIO,
        nullable=False,
    )
    fonte: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    ano: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    comentario: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    url_origem: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    alternativas: Mapped[List["Alternativa"]] = relationship(
        "Alternativa", back_populates="questao", cascade="all, delete-orphan",
        order_by="Alternativa.letra"
    )
    topicos: Mapped[List["Topico"]] = relationship(
        "Topico", secondary=questao_topico, back_populates="questoes"
    )
    referencias: Mapped[List["Referencia"]] = relationship(
        "Referencia", back_populates="questao", cascade="all, delete-orphan"
    )

    @property
    def alternativa_correta(self) -> Optional["Alternativa"]:
        for alt in self.alternativas:
            if alt.is_correta:
                return alt
        return None

    def __repr__(self):
        area_val = self.area.value if hasattr(self.area, "value") else self.area
        return f"<Questao id={self.id} area={area_val}>"


class Alternativa(Base):
    __tablename__ = "alternativas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    questao_id: Mapped[int] = mapped_column(Integer, ForeignKey("questoes.id"), nullable=False)
    letra: Mapped[str] = mapped_column(String(1), nullable=False)  # A, B, C, D (padrão OAB/FGV)
    texto: Mapped[str] = mapped_column(Text, nullable=False)
    is_correta: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    questao: Mapped["Questao"] = relationship("Questao", back_populates="alternativas")

    def __repr__(self):
        return f"<Alternativa {self.letra} {'*' if self.is_correta else ''}>"


class Referencia(Base):
    __tablename__ = "referencias"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    questao_id: Mapped[int] = mapped_column(Integer, ForeignKey("questoes.id"), nullable=False)
    titulo: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    autores: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    pagina: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    questao: Mapped["Questao"] = relationship("Questao", back_populates="referencias")

    def __repr__(self):
        return f"<Referencia {self.titulo}>"
