const { Sequelize, DataTypes } = require('sequelize');
require('dotenv').config();

// Configuração da conexão com o MySQL (Hostinger ou Local)
const sequelize = new Sequelize(
    process.env.DB_NAME || 'oabq',
    process.env.DB_USER || 'root',
    process.env.DB_PASS || 'password',
    {
        host: process.env.DB_HOST || 'localhost',
        dialect: 'mysql',
        logging: false,
        pool: {
            max: 5,
            min: 0,
            acquire: 30000,
            idle: 10000
        }
    }
);

// Modelos equivalentes ao SQLAlchemy (OAB 48º Exame / FGV)
const Questao = sequelize.define('Questao', {
    id: { type: DataTypes.INTEGER, primaryKey: true, autoIncrement: true },
    enunciado: { type: DataTypes.TEXT, allowNull: false },
    vinheta: { type: DataTypes.TEXT },
    area: { type: DataTypes.STRING(100), allowNull: false },
    nivel: { type: DataTypes.STRING(20), allowNull: false }, // facil, medio, dificil
    ano: { type: DataTypes.INTEGER },
    fonte: { type: DataTypes.STRING(300) },
    comentario: { type: DataTypes.TEXT },
    url_origem: { type: DataTypes.STRING(500) }
}, {
    tableName: 'questoes',
    timestamps: false
});

const Alternativa = sequelize.define('Alternativa', {
    id: { type: DataTypes.INTEGER, primaryKey: true, autoIncrement: true },
    letra: { type: DataTypes.STRING(1), allowNull: false }, // A, B, C, D
    texto: { type: DataTypes.TEXT, allowNull: false },
    is_correta: { type: DataTypes.BOOLEAN, defaultValue: false, field: 'is_correta' },
    questao_id: { type: DataTypes.INTEGER, allowNull: false }
}, {
    tableName: 'alternativas',
    timestamps: false
});

const Topico = sequelize.define('Topico', {
    id: { type: DataTypes.INTEGER, primaryKey: true, autoIncrement: true },
    nome: { type: DataTypes.STRING(200), unique: true, allowNull: false },
    area: { type: DataTypes.STRING(100), allowNull: true },
    descricao: { type: DataTypes.TEXT, allowNull: true }
}, {
    tableName: 'topicos',
    timestamps: false
});

const Referencia = sequelize.define('Referencia', {
    id: { type: DataTypes.INTEGER, primaryKey: true, autoIncrement: true },
    questao_id: { type: DataTypes.INTEGER, allowNull: false },
    titulo: { type: DataTypes.STRING(300) },
    autores: { type: DataTypes.STRING(500) },
    pagina: { type: DataTypes.STRING(50) },
    url: { type: DataTypes.STRING(500) }
}, {
    tableName: 'referencias',
    timestamps: false
});

const QuestaoTopico = sequelize.define('QuestaoTopico', {}, {
    tableName: 'questao_topico',
    timestamps: false
});

// Relacionamentos
Questao.hasMany(Alternativa, { foreignKey: 'questao_id', as: 'alternativas', onDelete: 'CASCADE' });
Alternativa.belongsTo(Questao, { foreignKey: 'questao_id' });

Questao.hasMany(Referencia, { foreignKey: 'questao_id', as: 'referencias', onDelete: 'CASCADE' });
Referencia.belongsTo(Questao, { foreignKey: 'questao_id' });

Questao.belongsToMany(Topico, { through: QuestaoTopico, as: 'topicos', foreignKey: 'questao_id' });
Topico.belongsToMany(Questao, { through: QuestaoTopico, as: 'questoes', foreignKey: 'topico_id' });

module.exports = {
    sequelize,
    Questao,
    Alternativa,
    Topico,
    Referencia,
    QuestaoTopico
};
